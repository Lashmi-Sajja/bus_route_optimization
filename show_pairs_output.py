import pandas as pd

df = pd.read_csv('route_pairs_with_edges_updated.csv')

# Summary by route
route_summary = df.groupby('route_id').agg({
    'pair': 'count',
    'edge_found': 'sum'
}).rename(columns={'pair': 'total_pairs', 'edge_found': 'edges_found'})

route_summary['coverage_percent'] = (route_summary['edges_found'] / route_summary['total_pairs'] * 100).round(1)

print("ROUTE PAIRS AND EDGES ANALYSIS")
print("=" * 50)
print(f"Total pairs: {len(df)}")
print(f"Edges found: {df['edge_found'].sum()}")
print(f"Overall coverage: {(df['edge_found'].sum() / len(df) * 100):.1f}%")
print()

print("BY ROUTE:")
for route_id in sorted(df['route_id'].unique()):
    route_data = df[df['route_id'] == route_id]
    edges_found = route_data['edge_found'].sum()
    total = len(route_data)
    print(f"Route {route_id}: {edges_found}/{total} pairs ({(edges_found/total*100):.1f}%)")

print("\nALL PAIRS WITH EDGES:")
edges_found = df[df['edge_found'] == True]
for _, row in edges_found.iterrows():
    print(f"Route {row['route_id']}: {row['pair']} - {row['distance_km']:.3f}km, {row['travel_time_minutes']:.1f}min")
