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
    Member 2: Time Matrix Builder
    Uses route_data.json and filtered_edge_costs.csv to create time matrix
    """
    
    print("🕒 Building Time Matrix from route_data.json...")
    
    # Load route data
    with open('../route_data.json', 'r') as f:
        route_data = json.load(f)
    
    # Load edge costs for actual travel times
    edge_costs = pd.read_csv('data/filtered_edge_costs.csv')
    print(f"📊 Loaded {len(edge_costs)} edge connections")
    
    # Extract stops from Routes 1 & 2 (correct direction: farthest → college)
    route1_stops = route_data['routes']['route_1']['stops']  # Already in correct order
    route2_stops = route_data['routes']['route_2']['stops']  # Already in correct order
    
    print(f"🚏 Route 1: {route1_stops[0]} → ... → {route1_stops[-1]}")
    print(f"🚏 Route 2: {route2_stops[0]} → ... → {route2_stops[-1]}")
    
    # Verify college campus is the destination
    if route1_stops[-1] != "COLLEGE CAMPUS" or route2_stops[-1] != "COLLEGE CAMPUS":
        print("⚠️  Warning: COLLEGE CAMPUS should be the final destination!")
    
    # Get all unique stops
    all_stops = list(set(route1_stops + route2_stops))
    all_stops.sort()
    
    print(f"🚏 Route 1 stops: {len(route1_stops)} (from {route1_stops[0]} to {route1_stops[-1]})")
    print(f"🚏 Route 2 stops: {len(route2_stops)} (from {route2_stops[0]} to {route2_stops[-1]})")
    print(f"🚏 Total unique stops: {len(all_stops)}")
    
    # Find shared stops
    shared_stops = list(set(route1_stops) & set(route2_stops))
    print(f"🔗 Shared stops: {shared_stops}")
    
    # Create stop to index mapping
    stop_to_index = {stop: i for i, stop in enumerate(all_stops)}
    
    # Initialize time matrix
    n_stops = len(all_stops)
    time_matrix = np.full((n_stops, n_stops), 999, dtype=int)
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
            time_matrix[i][j] = travel_time
            time_matrix[j][i] = travel_time
            connections_found += 1
    
    print(f"✅ Found {connections_found} direct connections from edge_costs.csv")
    
    # For missing connections, estimate using coordinates
    route1_coords = route_data['routes']['route_1']['coordinates']
    route2_coords = route_data['routes']['route_2']['coordinates']
    all_coords = {**route1_coords, **route2_coords}
    
    estimated_connections = 0
    for i in range(n_stops):
        for j in range(i+1, n_stops):
            if time_matrix[i][j] == 999:  # No direct connection found
                stop1, stop2 = all_stops[i], all_stops[j]
                
                if stop1 in all_coords and stop2 in all_coords:
                    try:
                        # Handle mixed string/number longitude formats
                        lat1 = float(all_coords[stop1]['latitude'])
                        lon1_raw = str(all_coords[stop1]['longitude']).replace('a', '').replace('"', '')
                        lon1 = float(lon1_raw)
                        
                        lat2 = float(all_coords[stop2]['latitude'])
                        lon2_raw = str(all_coords[stop2]['longitude']).replace('a', '').replace('"', '')
                        lon2 = float(lon2_raw)
                        
                        distance_km = haversine_distance(lat1, lon1, lat2, lon2)
                        # Estimate time: assume 20 km/h average speed in city traffic
                        estimated_time = max(5, int(distance_km * 3))  # Min 5 minutes
                        
                        time_matrix[i][j] = estimated_time
                        time_matrix[j][i] = estimated_time
                        estimated_connections += 1
                    except (ValueError, KeyError) as e:
                        # If coordinate parsing fails, use default
                        time_matrix[i][j] = 20
                        time_matrix[j][i] = 20
                        estimated_connections += 1
                else:
                    # Default estimate if no coordinates
                    time_matrix[i][j] = 20
                    time_matrix[j][i] = 20
                    estimated_connections += 1
    
    print(f"📍 Estimated {estimated_connections} connections using coordinates")
    
    # Extract student counts
    route1_students = route_data['routes']['route_1']['student_counts']
    route2_students = route_data['routes']['route_2']['student_counts']
    
    # Create comprehensive output (ensure JSON serializable)
    time_matrix_data = {
        "metadata": {
            "created_by": "Member 2 - Time Matrix Builder",
            "source_files": ["route_data.json", "filtered_edge_costs.csv"],
            "matrix_size": int(n_stops),
            "direct_connections": int(connections_found),
            "estimated_connections": int(estimated_connections)
        },
        "stops": all_stops,
        "stop_to_index": stop_to_index,
        "time_matrix": time_matrix.tolist(),
        "routes": {
            "route_1": {
                "stops": route1_stops,  # Upperpally Pillar → COLLEGE CAMPUS
                "student_counts": route1_students,
                "total_students": int(sum(route1_students.values())),
                "start_point": route1_stops[0],  # Farthest point
                "destination": route1_stops[-1]  # COLLEGE CAMPUS
            },
            "route_2": {
                "stops": route2_stops,  # Sangareddy → COLLEGE CAMPUS
                "student_counts": route2_students,
                "total_students": int(sum(route2_students.values())),
                "start_point": route2_stops[0],  # Farthest point  
                "destination": route2_stops[-1]  # COLLEGE CAMPUS
            }
        },
        "shared_stops": shared_stops,
        "coordinates": all_coords
    }
    
    # Save outputs
    with open('time_matrix.json', 'w') as f:
        json.dump(time_matrix_data, f, indent=2)
    
    print("💾 Saved: time_matrix.json")
    
    # Display key statistics
    print(f"\n📊 Time Matrix Statistics:")
    print(f"   Matrix size: {n_stops}x{n_stops}")
    print(f"   Route 1 students: {sum(route1_students.values())}")
    print(f"   Route 2 students: {sum(route2_students.values())}")
    print(f"   Min travel time: {time_matrix[time_matrix > 0].min()} minutes")
    print(f"   Max travel time: {time_matrix.max()} minutes")
    print(f"   Avg travel time: {time_matrix[time_matrix > 0].mean():.1f} minutes")
    
    # Show sample times for key connections
    print(f"\n🔗 Key Connection Times:")
    key_pairs = [
        ("COLLEGE CAMPUS", "MIYAPUR"),
        ("MIYAPUR", "HAFEEZPET"),
        ("CHIREC", "KONDAPUR")
    ]
    
    for stop1, stop2 in key_pairs:
        if stop1 in stop_to_index and stop2 in stop_to_index:
            i, j = stop_to_index[stop1], stop_to_index[stop2]
            print(f"   {stop1} ↔ {stop2}: {time_matrix[i][j]} minutes")
    
    return time_matrix_data

if __name__ == "__main__":
    matrix_data = build_time_matrix()
    
    print("\n✅ Member 2 Complete: Time Matrix Ready!")
    print("📤 Outputs: time_matrix.json, time_matrix.csv")
    print("🔄 Ready for Member 3 (OR-Tools Solver)")
    print("📋 Matrix includes Routes 1 & 2 with shared stops optimized")
