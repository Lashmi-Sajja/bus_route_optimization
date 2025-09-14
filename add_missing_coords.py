import pandas as pd
import json

# New coordinates to add
new_coords = [
    {"name": "Upperpally Pillar no 175", "latitude": 17.3564, "longitude": 78.4113},
    {"name": "LANGAR HOUSE", "latitude": 17.37815, "longitude": 78.42078},
    {"name": "ALLWYN COLONY X  ROAD", "latitude": 17.4945, "longitude": 78.3522},
    {"name": "ISNAPUR", "latitude": 17.5496, "longitude": 78.2049},
    {"name": "ISNAPUR  ROAD", "latitude": 17.52185, "longitude": 78.20160},
    {"name": "JYOTHI THEATRE", "latitude": 17.50285, "longitude": 78.31227}
]

# Read existing coordinates
coords_df = pd.read_csv('/home/aps/bus_optimisation/data_foundation/locations_with_coords.csv')

# Add new coordinates
for coord in new_coords:
    if coord["name"] not in coords_df['name'].values:
        new_id = coords_df['id'].max() + 1
        new_row = pd.DataFrame({
            'id': [new_id],
            'name': [coord["name"]],
            'latitude': [coord["latitude"]],
            'longitude': [coord["longitude"]]
        })
        coords_df = pd.concat([coords_df, new_row], ignore_index=True)

# Save updated coordinates
coords_df.to_csv('/home/aps/bus_optimisation/data_foundation/locations_with_coords.csv', index=False)

# Update route data
coords_mapping = {row['name']: {'latitude': row['latitude'], 'longitude': row['longitude']} 
                 for _, row in coords_df.iterrows()}

# Read route stops
route_stops = pd.read_csv('/home/aps/bus_optimisation/route_stops_with_students.csv')
routes_1_2 = route_stops[route_stops['route_id'].isin([1, 2])]

# Read student data
student_data = pd.read_csv('/home/aps/bus_optimisation/data_foundation/student_data.csv')
student_counts = student_data['halt'].value_counts().to_dict()

route_1_stops = routes_1_2[routes_1_2['route_id'] == 1]['stop_name'].tolist()
route_2_stops = routes_1_2[routes_1_2['route_id'] == 2]['stop_name'].tolist()

# Create updated route data
output_data = {
    "routes": {
        "route_1": {
            "stops": route_1_stops,
            "student_counts": {stop: student_counts.get(stop, 0) for stop in route_1_stops},
            "coordinates": {stop: coords_mapping.get(stop, {"latitude": None, "longitude": None})
                          for stop in route_1_stops}
        },
        "route_2": {
            "stops": route_2_stops,
            "student_counts": {stop: student_counts.get(stop, 0) for stop in route_2_stops},
            "coordinates": {stop: coords_mapping.get(stop, {"latitude": None, "longitude": None})
                          for stop in route_2_stops}
        }
    }
}

# Calculate updated summary
coords_count = 0
for route_key in ['route_1', 'route_2']:
    for stop in output_data['routes'][route_key]['coordinates']:
        if output_data['routes'][route_key]['coordinates'][stop]['latitude'] is not None:
            coords_count += 1

output_data["summary"] = {
    "total_stops_route_1": len(route_1_stops),
    "total_stops_route_2": len(route_2_stops),
    "total_students_route_1": sum(routes_1_2[routes_1_2['route_id'] == 1]['student_count']),
    "total_students_route_2": sum(routes_1_2[routes_1_2['route_id'] == 2]['student_count']),
    "stops_with_coordinates": coords_count
}

# Save updated route data
with open('/home/aps/bus_optimisation/route_data.json', 'w') as f:
    json.dump(output_data, f, indent=2)

print(f"Added {len(new_coords)} new coordinates")
print(f"Updated coordinates coverage: {coords_count} stops")
print("Files updated: locations_with_coords.csv and route_data.json")
