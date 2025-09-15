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

def build_time_matrix():
    """
    Builds a time matrix from route data and edge costs.
    """
    
    print("Building Time Matrix...")
    
    # Load route data
    with open('../route_data.json', 'r') as f:
        route_data = json.load(f)
    
    # Load edge costs for actual travel times
    edge_costs = pd.read_csv('data/filtered_edge_costs.csv')
    print(f"Loaded {len(edge_costs)} edge connections")
    
    # Extract stops from Routes 1 & 2
    route1_stops = route_data['routes']['route_1']['stops']
    route2_stops = route_data['routes']['route_2']['stops']
    
    print(f"Route 1: {route1_stops[0]} -> ... -> {route1_stops[-1]}")
    print(f"Route 2: {route2_stops[0]} -> ... -> {route2_stops[-1]}")
    
    # Verify college campus is the destination
    if route1_stops[-1] != "COLLEGE CAMPUS" or route2_stops[-1] != "COLLEGE CAMPUS":
        print("Warning: COLLEGE CAMPUS should be the final destination!")
    
    # Get all unique stops
    all_stops = sorted(list(set(route1_stops + route2_stops)))
    
    print(f"Route 1 stops: {len(route1_stops)}")
    print(f"Route 2 stops: {len(route2_stops)}")
    print(f"Total unique stops: {len(all_stops)}")
    
    # Find shared stops
    shared_stops = list(set(route1_stops) & set(route2_stops))
    print(f"Shared stops: {shared_stops}")
    
    # Create stop to index mapping
    stop_to_index = {stop: i for i, stop in enumerate(all_stops)}
    
    # Initialize time matrix
    n_stops = len(all_stops)
    time_matrix = np.full((n_stops, n_stops), -1, dtype=int)
    np.fill_diagonal(time_matrix, 0)
    
    # Fill matrix with actual travel times from edge_costs
    connections_found = 0
    for _, row in edge_costs.iterrows():
        node1 = row['node1_name']
        node2 = row['node2_name']
        travel_time = int(row['travel_time_minutes'])
        
        if node1 in stop_to_index and node2 in stop_to_index:
            i = stop_to_index[node1]
            j = stop_to_index[node2]
            if time_matrix[i][j] == -1:
                time_matrix[i][j] = travel_time
                time_matrix[j][i] = travel_time
                connections_found += 1
    
    print(f"Found {connections_found} direct connections from edge_costs.csv")
    
    # For missing connections, estimate using coordinates
    route1_coords = route_data['routes']['route_1']['coordinates']
    route2_coords = route_data['routes']['route_2']['coordinates']
    all_coords = {**route1_coords, **route2_coords}
    
    estimated_connections = 0
    for i in range(n_stops):
        for j in range(i + 1, n_stops):
            if time_matrix[i][j] == -1:  # No direct connection found
                stop1, stop2 = all_stops[i], all_stops[j]
                
                if stop1 in all_coords and stop2 in all_coords:
                    try:
                        lat1 = float(all_coords[stop1]['latitude'])
                        lon1_raw = str(all_coords[stop1]['longitude']).replace('a', '').replace('"', '') # Corrected escaping for "
                        lon1 = float(lon1_raw)
                        
                        lat2 = float(all_coords[stop2]['latitude'])
                        lon2_raw = str(all_coords[stop2]['longitude']).replace('a', '').replace('"', '') # Corrected escaping for "
                        lon2 = float(lon2_raw)
                        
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
    
    # Extract student counts
    route1_students = route_data['routes']['route_1']['student_counts']
    route2_students = route_data['routes']['route_2']['student_counts']
    
    # Create comprehensive output
    time_matrix_data = {
        "metadata": {
            "created_by": "Gemini Time Matrix Builder",
            "source_files": ["../route_data.json", "data/filtered_edge_costs.csv"],
            "matrix_size": int(n_stops),
            "direct_connections": int(connections_found),
            "estimated_connections": int(estimated_connections)
        },
        "stops": all_stops,
        "stop_to_index": stop_to_index,
        "time_matrix": time_matrix.tolist(),
        "routes": {
            "route_1": {
                "stops": route1_stops,
                "student_counts": route1_students,
                "total_students": int(sum(route1_students.values())),
                "start_point": route1_stops[0],
                "destination": route1_stops[-1]
            },
            "route_2": {
                "stops": route2_stops,
                "student_counts": route2_students,
                "total_students": int(sum(route2_students.values())),
                "start_point": route2_stops[0],
                "destination": route2_stops[-1]
            }
        },
        "shared_stops": shared_stops,
        "coordinates": all_coords
    }
    
    # Save outputs
    with open('time_matrix.json', 'w') as f:
        json.dump(time_matrix_data, f, indent=2)
    
    print("Saved: time_matrix.json")
    
    # Display key statistics
    print("\nTime Matrix Statistics:")
    print(f"   Matrix size: {n_stops}x{n_stops}")
    print(f"   Route 1 students: {sum(route1_students.values())}")
    print(f"   Route 2 students: {sum(route2_students.values())}")
    if np.any(time_matrix > 0):
        print(f"   Min travel time: {time_matrix[time_matrix > 0].min()} minutes")
    if np.any((time_matrix > 0) & (time_matrix != 999)):
        print(f"   Max travel time: {time_matrix[time_matrix != 999].max()} minutes")
        print(f"   Avg travel time: {time_matrix[(time_matrix > 0) & (time_matrix != 999)].mean():.1f} minutes")

    return time_matrix_data

if __name__ == "__main__":
    matrix_data = build_time_matrix()
    print("\nTime Matrix Ready!")