import json
import csv
import math

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two coordinates (Haversine formula)"""
    R = 6371  # Earth radius in km
    
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c

def extract_real_distances():
    """Extract real distances and times from available data"""
    
    # Load coordinates
    coords = {}
    with open('data_foundation/locations_with_coords.csv', 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                lat = float(row['latitude'])
                lon = float(row['longitude'])
                coords[row['name']] = {'lat': lat, 'lon': lon}
            except ValueError:
                # Skip invalid coordinates
                continue
    
    # Load existing route times from CSV
    route_times = {}
    with open('all_route_pairs_complete.csv', 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            from_stop = row['from_location']
            to_stop = row['to_location']
            
            if row['edge_found'] == 'True':
                distance = float(row['distance_km'])
                time = float(row['travel_time_minutes'])
            else:
                distance = float(row['distance_km']) if row['distance_km'] else 2.0
                time = float(row['travel_time_minutes']) if row['travel_time_minutes'] else 8.0
            
            route_times[f"{from_stop}--{to_stop}"] = {
                'distance_km': distance,
                'time_minutes': time
            }
    
    # Load adjacency list times
    with open('data_foundation/network_adjacency_list.json', 'r') as f:
        adjacency = json.load(f)
    
    # Load unified network for node mapping
    with open('unified_bus_network.json', 'r') as f:
        network = json.load(f)
    
    nodes = network['nodes']
    node_names = [node['name'] for node in nodes]
    
    # Create distance/time matrix
    n = len(nodes)
    distance_matrix = [[0 if i == j else None for j in range(n)] for i in range(n)]
    time_matrix = [[0 if i == j else None for j in range(n)] for i in range(n)]
    
    # Fill from route CSV data
    for i, node1 in enumerate(nodes):
        for j, node2 in enumerate(nodes):
            if i != j:
                name1, name2 = node1['name'], node2['name']
                
                # Check direct route data
                key = f"{name1}--{name2}"
                if key in route_times:
                    distance_matrix[i][j] = route_times[key]['distance_km']
                    time_matrix[i][j] = route_times[key]['time_minutes']
                
                # Check adjacency list
                elif str(node1['node_id']) in adjacency:
                    for conn in adjacency[str(node1['node_id'])]:
                        if conn['destination'] == node2['node_id']:
                            time_matrix[i][j] = conn['travel_time']
                            # Estimate distance from time (assuming 25 km/h avg speed)
                            distance_matrix[i][j] = conn['travel_time'] * 25 / 60
                
                # Calculate from coordinates if available
                elif name1 in coords and name2 in coords:
                    coord1, coord2 = coords[name1], coords[name2]
                    dist = calculate_distance(coord1['lat'], coord1['lon'], 
                                            coord2['lat'], coord2['lon'])
                    distance_matrix[i][j] = dist
                    # Estimate time (assuming 25 km/h in city traffic)
                    time_matrix[i][j] = dist * 60 / 25
    
    # Fill remaining gaps with estimates
    for i in range(n):
        for j in range(n):
            if i != j and time_matrix[i][j] is None:
                # Use average time based on available data
                valid_times = [t for row in time_matrix for t in row if t is not None and t > 0]
                if valid_times:
                    avg_time = sum(valid_times) / len(valid_times)
                    time_matrix[i][j] = avg_time
                    distance_matrix[i][j] = avg_time * 25 / 60
                else:
                    time_matrix[i][j] = 30  # 30 min default
                    distance_matrix[i][j] = 12.5  # 12.5 km default
    
    # Save results
    result = {
        'nodes': [{'id': i, 'name': node['name']} for i, node in enumerate(nodes)],
        'distance_matrix_km': distance_matrix,
        'time_matrix_minutes': time_matrix,
        'stats': {
            'total_nodes': n,
            'coordinate_matches': len([name for name in node_names if name in coords]),
            'route_data_pairs': len(route_times),
            'adjacency_connections': sum(len(conns) for conns in adjacency.values())
        }
    }
    
    with open('real_distances_times.json', 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"Extracted distances/times for {n} nodes:")
    print(f"- Coordinate matches: {result['stats']['coordinate_matches']}")
    print(f"- Route data pairs: {result['stats']['route_data_pairs']}")
    print(f"- Adjacency connections: {result['stats']['adjacency_connections']}")
    
    return result

if __name__ == "__main__":
    extract_real_distances()
