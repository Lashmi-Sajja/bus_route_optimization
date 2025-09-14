import pandas as pd

# Load the results
df = pd.read_csv('route_pairs_with_edges.csv')

# Summary by route
route_summary = df.groupby('route_id').agg({
    'pair': 'count',
    'edge_found': 'sum'
}).rename(columns={'pair': 'total_pairs', 'edge_found': 'edges_found'})

route_summary['edges_missing'] = route_summary['total_pairs'] - route_summary['edges_found']
route_summary['coverage_percent'] = (route_summary['edges_found'] / route_summary['total_pairs'] * 100).round(1)

print("Route Pairs Summary:")
print("=" * 60)
print(route_summary)

print(f"\nOverall Summary:")
print(f"Total pairs across all routes: {len(df)}")
print(f"Total edges found: {df['edge_found'].sum()}")
print(f"Total edges missing: {(~df['edge_found']).sum()}")
print(f"Overall coverage: {(df['edge_found'].sum() / len(df) * 100):.1f}%")

# Show pairs with edges found
print(f"\nPairs with edges found:")
edges_found = df[df['edge_found'] == True][['route_id', 'pair', 'distance_km', 'travel_time_minutes']]
print(edges_found.to_string(index=False))
