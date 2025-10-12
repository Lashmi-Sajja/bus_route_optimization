import pandas as pd
import json
import numpy as np
from math import radians, cos, sin, asin, sqrt

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two points using Haversine formula"""
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371  # Earth radius in kilometers
    return c * r

def build_comprehensive_time_matrix():
    """
    Builds a comprehensive time matrix for all locations from locations_with_coords.csv.
    """

    print("Building Comprehensive Time Matrix...")

    # Load locations with coordinates
    locations_df = pd.read_csv('/home/trupti/Projects/bus_optimisation/trash/OR_Tools/data/locations_with_coords.csv')
    print(f"Loaded {len(locations_df)} locations from locations_with_coords.csv")

    all_stops = sorted(locations_df['name'].tolist())
    all_coords = {}
    for index, row in locations_df.iterrows():
        stop_name = row['name']
        # Handle potential string formatting issues in longitude
        lon_raw = str(row['longitude']).replace('a', '').replace('"', '')
        all_coords[stop_name] = {
            'latitude': float(row['latitude']),
            'longitude': float(lon_raw)
        }

    print(f"Total unique stops: {len(all_stops)}")

    # Create stop to index mapping
    stop_to_index = {stop: i for i, stop in enumerate(all_stops)}

    # Initialize time matrix
    n_stops = len(all_stops)
    time_matrix = np.full((n_stops, n_stops), -1, dtype=int)
    np.fill_diagonal(time_matrix, 0)

    # Load edge costs for actual travel times (if available and relevant for all stops)
    # For now, we will assume filtered_edge_costs.csv is not comprehensive for all 157 locations
    # and rely primarily on estimated connections.
    # If a comprehensive edge_costs.csv for all 157 locations exists, it should be loaded here.
    # For this task, we will skip loading edge_costs.csv and rely on haversine distance.
    connections_found = 0 # No direct connections from edge_costs.csv for all 157 locations assumed

    estimated_connections = 0
    for i in range(n_stops):
        for j in range(i + 1, n_stops):
            if time_matrix[i][j] == -1:  # No direct connection found
                stop1, stop2 = all_stops[i], all_stops[j]

                if stop1 in all_coords and stop2 in all_coords:
                    try:
                        lat1 = float(all_coords[stop1]['latitude'])
                        lon1 = float(all_coords[stop1]['longitude'])

                        lat2 = float(all_coords[stop2]['latitude'])
                        lon2 = float(all_coords[stop2]['longitude'])

                        distance_km = haversine_distance(lat1, lon1, lat2, lon2)
                        # Estimate time: assume 20 km/h average speed in city traffic
                        estimated_time = max(5, int(distance_km * 3))  # Min 5 minutes

                        time_matrix[i][j] = estimated_time
                        time_matrix[j][i] = estimated_time
                        estimated_connections += 1
                    except (ValueError, KeyError) as e:
                        print(f"Could not process coordinates for {(stop1, stop2)}: {e}. Using default.")
                        time_matrix[i][j] = 20 # default
                        time_matrix[j][i] = 20 # default
                        estimated_connections += 1
                else:
                    # Default estimate if no coordinates
                    print(f"No coordinates for {(stop1, stop2)}. Using default.")
                    time_matrix[i][j] = 20 # default
                    time_matrix[j][i] = 20 # default
                    estimated_connections += 1

    # Replace any remaining -1 with a default value
    time_matrix[time_matrix == -1] = 999 # A large number for disconnected stops

    print(f"Estimated {estimated_connections} connections using coordinates or defaults.")

    # Create comprehensive output
    time_matrix_data = {
        "metadata": {
            "created_by": "Gemini Comprehensive Time Matrix Builder",
            "source_files": ["../../BRO/Bvrith_Bus_Graph/locations_with_coords.csv"],
            "matrix_size": int(n_stops),
            "direct_connections": int(connections_found),
            "estimated_connections": int(estimated_connections)
        },
        "stops": all_stops,
        "stop_to_index": stop_to_index,
        "time_matrix": time_matrix.tolist(),
        "coordinates": all_coords
    }

    # Save outputs
    output_file_path = 'comprehensive_time_matrix.json'
    with open(output_file_path, 'w') as f:
        json.dump(time_matrix_data, f, indent=2)

    print(f"Saved: {output_file_path}")

    # Display key statistics
    print("\nTime Matrix Statistics:")
    print(f"   Matrix size: {n_stops}x{n_stops}")
    if np.any(time_matrix > 0):
        print(f"   Min travel time: {time_matrix[time_matrix > 0].min()} minutes")
    if np.any((time_matrix > 0) & (time_matrix != 999)):
        print(f"   Max travel time: {time_matrix[time_matrix != 999].max()} minutes")
        print(f"   Avg travel time: {time_matrix[(time_matrix > 0) & (time_matrix != 999)].mean():.1f} minutes")

    return time_matrix_data

if __name__ == "__main__":
    matrix_data = build_comprehensive_time_matrix()
    print("\nComprehensive Time Matrix Ready!")
