import pandas as pd
import json
import math

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two points using Haversine formula"""
    R = 6371  # Earth's radius in kilometers
    
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c

# Read route data
with open('/home/aps/bus_optimisation/route_data.json', 'r') as f:
    route_data = json.load(f)

# Get all stops with coordinates
all_stops = set()
stop_coords = {}
for route in route_data['routes'].values():
    for stop in route['stops']:
        all_stops.add(stop)
        coords = route['coordinates'][stop]
        if coords['latitude'] is not None:
            stop_coords[stop] = coords

all_stops = sorted(list(all_stops))

# Read edge costs data
edge_costs = pd.read_csv('/home/aps/bus_optimisation/data_foundation/filtered_edge_costs.csv')

# Build matrices
time_matrix = {}
distance_matrix = {}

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

# Fill with edge costs data
direct_connections = 0
for _, row in edge_costs.iterrows():
    node1_name = row['node1_name']
    node2_name = row['node2_name']
    
    if node1_name in all_stops and node2_name in all_stops:
        time_matrix[node1_name][node2_name] = row['travel_time_minutes']
        distance_matrix[node1_name][node2_name] = row['distance_km']
        direct_connections += 1

# Fill missing connections using coordinate-based calculations
estimated_connections = 0
for stop1 in all_stops:
    for stop2 in all_stops:
        if stop1 != stop2 and time_matrix[stop1][stop2] is None:
            if stop1 in stop_coords and stop2 in stop_coords:
                # Calculate distance using coordinates
                coords1 = stop_coords[stop1]
                coords2 = stop_coords[stop2]
                
                dist_km = haversine_distance(
                    float(coords1['latitude']), float(coords1['longitude']),
                    float(coords2['latitude']), float(coords2['longitude'])
                )
                
                # Estimate travel time (assuming 25 km/h average speed in city)
                travel_time = (dist_km / 25) * 60  # Convert to minutes
                
                distance_matrix[stop1][stop2] = round(dist_km, 3)
                time_matrix[stop1][stop2] = round(travel_time, 2)
                estimated_connections += 1

# Count final missing connections
total_pairs = len(all_stops) * (len(all_stops) - 1)
final_missing = 0
for stop1 in all_stops:
    for stop2 in all_stops:
        if stop1 != stop2 and time_matrix[stop1][stop2] is None:
            final_missing += 1

# Create output
output_data = {
    "stops": all_stops,
    "time_matrix": time_matrix,
    "distance_matrix": distance_matrix,
    "metadata": {
        "total_stops": len(all_stops),
        "total_possible_connections": total_pairs,
        "direct_connections": direct_connections,
        "estimated_connections": estimated_connections,
        "missing_connections": final_missing,
        "coverage_percentage": round(((direct_connections + estimated_connections) / total_pairs) * 100, 2)
    },
    "routes": {
        "route_1": route_data['routes']['route_1']['stops'],
        "route_2": route_data['routes']['route_2']['stops']
    }
}

with open('/home/aps/bus_optimisation/time_matrix.json', 'w') as f:
    json.dump(output_data, f, indent=2)

print(f"Enhanced time matrix built for {len(all_stops)} stops")
print(f"Direct connections: {direct_connections}")
print(f"Estimated connections: {estimated_connections}")
print(f"Missing connections: {final_missing}")
print(f"Total coverage: {output_data['metadata']['coverage_percentage']}%")
