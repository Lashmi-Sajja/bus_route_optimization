import json
import pandas as pd

# Load route data
with open('data_foundation/vrp_routes (1).json', 'r') as f:
    routes = json.load(f)

# Load edge costs
edges_df = pd.read_csv('data_foundation/filtered_edge_costs.csv')

# Create pairs for each route and find edges
route_pairs = []

for route in routes:
    route_id = route['route_id']
    locations = route['locations']
    
    if len(locations) < 2:
        continue
    
    # Create consecutive pairs
    for i in range(len(locations) - 1):
        from_loc = locations[i]
        to_loc = locations[i + 1]
        
        # Find edge in both directions
        edge = edges_df[
            ((edges_df['node1_name'] == from_loc) & (edges_df['node2_name'] == to_loc)) |
            ((edges_df['node1_name'] == to_loc) & (edges_df['node2_name'] == from_loc))
        ]
        
        pair_info = {
            'route_id': route_id,
            'pair': f"{from_loc}--{to_loc}",
            'from_location': from_loc,
            'to_location': to_loc,
            'edge_found': not edge.empty
        }
        
        if not edge.empty:
            pair_info.update({
                'distance_km': edge.iloc[0]['distance_km'],
                'travel_time_minutes': edge.iloc[0]['travel_time_minutes']
            })
        
        route_pairs.append(pair_info)

# Convert to DataFrame and save
pairs_df = pd.DataFrame(route_pairs)
pairs_df.to_csv('route_pairs_with_edges.csv', index=False)

# Print summary
print(f"Total pairs created: {len(pairs_df)}")
print(f"Pairs with edges found: {pairs_df['edge_found'].sum()}")
print(f"Pairs without edges: {(~pairs_df['edge_found']).sum()}")

# Show sample pairs
print("\nSample pairs:")
print(pairs_df.head(10)[['route_id', 'pair', 'edge_found', 'distance_km']])
