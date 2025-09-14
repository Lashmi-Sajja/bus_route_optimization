import pandas as pd
import json
import math
import re

def clean_coordinate(coord_str):
    if pd.isna(coord_str):
        return None
    cleaned = re.sub(r'[^0-9.-]', '', str(coord_str))
    try:
        return float(cleaned)
    except:
        return None

def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    return R * c

# Read data
with open('/home/aps/bus_optimisation/route_data.json', 'r') as f:
    route_data = json.load(f)

coords_df = pd.read_csv('/home/aps/bus_optimisation/data_foundation/locations_with_coords.csv')
coords_df['latitude'] = coords_df['latitude'].apply(clean_coordinate)
coords_df['longitude'] = coords_df['longitude'].apply(clean_coordinate)

coords_mapping = {}
for _, row in coords_df.iterrows():
    if pd.notna(row['latitude']) and pd.notna(row['longitude']):
        coords_mapping[row['name']] = {
            'latitude': row['latitude'],
            'longitude': row['longitude']
        }

edge_costs = pd.read_csv('/home/aps/bus_optimisation/data_foundation/filtered_edge_costs.csv')

def build_route_matrix(stops):
    time_matrix = {}
    distance_matrix = {}
    
    for stop1 in stops:
        time_matrix[stop1] = {}
        distance_matrix[stop1] = {}
        
        for stop2 in stops:
            if stop1 == stop2:
                time_matrix[stop1][stop2] = 0.0
                distance_matrix[stop1][stop2] = 0.0
            else:
                time_matrix[stop1][stop2] = None
                distance_matrix[stop1][stop2] = None
    
    # Fill with direct connections
    direct_connections = 0
    for _, row in edge_costs.iterrows():
        node1_name = row['node1_name']
        node2_name = row['node2_name']
        
        if node1_name in stops and node2_name in stops:
            time_matrix[node1_name][node2_name] = row['travel_time_minutes']
            distance_matrix[node1_name][node2_name] = row['distance_km']
            direct_connections += 1
    
    # Fill missing with coordinates
    estimated_connections = 0
    for stop1 in stops:
        for stop2 in stops:
            if stop1 != stop2 and time_matrix[stop1][stop2] is None:
                if stop1 in coords_mapping and stop2 in coords_mapping:
                    coords1 = coords_mapping[stop1]
                    coords2 = coords_mapping[stop2]
                    
                    dist_km = haversine_distance(
                        coords1['latitude'], coords1['longitude'],
                        coords2['latitude'], coords2['longitude']
                    )
                    
                    travel_time = (dist_km / 25) * 60
                    
                    distance_matrix[stop1][stop2] = round(dist_km, 3)
                    time_matrix[stop1][stop2] = round(travel_time, 2)
                    estimated_connections += 1
    
    total_pairs = len(stops) * (len(stops) - 1)
    missing = sum(1 for stop1 in stops for stop2 in stops 
                 if stop1 != stop2 and time_matrix[stop1][stop2] is None)
    
    return {
        "stops": stops,
        "time_matrix": time_matrix,
        "distance_matrix": distance_matrix,
        "metadata": {
            "total_stops": len(stops),
            "total_possible_connections": total_pairs,
            "direct_connections": direct_connections,
            "estimated_connections": estimated_connections,
            "missing_connections": missing,
            "coverage_percentage": round(((direct_connections + estimated_connections) / total_pairs) * 100, 2)
        }
    }

# Build separate matrices
route_1_stops = route_data['routes']['route_1']['stops']
route_2_stops = route_data['routes']['route_2']['stops']

route_1_matrix = build_route_matrix(route_1_stops)
route_2_matrix = build_route_matrix(route_2_stops)

# Create output
output_data = {
    "route_1": route_1_matrix,
    "route_2": route_2_matrix,
    "summary": {
        "route_1_stops": len(route_1_stops),
        "route_2_stops": len(route_2_stops),
        "route_1_coverage": route_1_matrix["metadata"]["coverage_percentage"],
        "route_2_coverage": route_2_matrix["metadata"]["coverage_percentage"]
    }
}

with open('/home/aps/bus_optimisation/time_matrix.json', 'w') as f:
    json.dump(output_data, f, indent=2)

print("SEPARATE TIME MATRICES BUILT:")
print(f"Route 1: {len(route_1_stops)} stops, {route_1_matrix['metadata']['coverage_percentage']}% coverage")
print(f"Route 2: {len(route_2_stops)} stops, {route_2_matrix['metadata']['coverage_percentage']}% coverage")
print("No cross-route connections!")
