import pandas as pd
import json
import numpy as np

# Read route data to get all stops
with open('/home/aps/bus_optimisation/route_data.json', 'r') as f:
    route_data = json.load(f)

# Get all unique stops from both routes
all_stops = set()
for route in route_data['routes'].values():
    all_stops.update(route['stops'])
all_stops = sorted(list(all_stops))

# Read edge costs data
edge_costs = pd.read_csv('/home/aps/bus_optimisation/data_foundation/filtered_edge_costs.csv')

# Build time matrix
time_matrix = {}
distance_matrix = {}

# Initialize with None for all pairs
for stop1 in all_stops:
    time_matrix[stop1] = {}
    distance_matrix[stop1] = {}
    for stop2 in all_stops:
        if stop1 == stop2:
            time_matrix[stop1][stop2] = 0.0
            distance_matrix[stop1][stop2] = 0.0
        else:
            time_matrix[stop1][stop2] = None
            distance_matrix[stop1][stop2] = None

# Fill matrix with available data
connections_found = 0
for _, row in edge_costs.iterrows():
    node1_name = row['node1_name']
    node2_name = row['node2_name']
    
    if node1_name in all_stops and node2_name in all_stops:
        time_matrix[node1_name][node2_name] = row['travel_time_minutes']
        distance_matrix[node1_name][node2_name] = row['distance_km']
        connections_found += 1

# Count missing connections
total_pairs = len(all_stops) * (len(all_stops) - 1)  # Exclude diagonal
missing_connections = 0
for stop1 in all_stops:
    for stop2 in all_stops:
        if stop1 != stop2 and time_matrix[stop1][stop2] is None:
            missing_connections += 1

# Create output data
output_data = {
    "stops": all_stops,
    "time_matrix": time_matrix,
    "distance_matrix": distance_matrix,
    "metadata": {
        "total_stops": len(all_stops),
        "total_possible_connections": total_pairs,
        "connections_found": connections_found,
        "missing_connections": missing_connections,
        "coverage_percentage": round((connections_found / total_pairs) * 100, 2)
    },
    "routes": {
        "route_1": route_data['routes']['route_1']['stops'],
        "route_2": route_data['routes']['route_2']['stops']
    }
}

# Save to JSON
with open('/home/aps/bus_optimisation/time_matrix.json', 'w') as f:
    json.dump(output_data, f, indent=2)

print(f"Time matrix built for {len(all_stops)} stops")
print(f"Connections found: {connections_found}")
print(f"Missing connections: {missing_connections}")
print(f"Coverage: {output_data['metadata']['coverage_percentage']}%")
print("Output saved to: time_matrix.json")
