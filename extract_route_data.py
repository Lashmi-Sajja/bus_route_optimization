import pandas as pd
import json

# Read route stops data and filter for Routes 1 & 2
route_stops = pd.read_csv('/home/aps/bus_optimisation/route_stops_with_students.csv')
routes_1_2 = route_stops[route_stops['route_id'].isin([1, 2])]

# Read student data and count students per stop
student_data = pd.read_csv('/home/aps/bus_optimisation/data_foundation/student_data.csv')
student_counts = student_data['halt'].value_counts().to_dict()

# Read coordinates data
coords_data = pd.read_csv('/home/aps/bus_optimisation/data_foundation/locations_with_coords.csv')
coords_mapping = {row['name']: {'latitude': row['latitude'], 'longitude': row['longitude']} 
                 for _, row in coords_data.iterrows()}

# Get route data
route_1_stops = routes_1_2[routes_1_2['route_id'] == 1]['stop_name'].tolist()
route_2_stops = routes_1_2[routes_1_2['route_id'] == 2]['stop_name'].tolist()

# Create output data structure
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

# Calculate summary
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

# Save to JSON
with open('/home/aps/bus_optimisation/route_data.json', 'w') as f:
    json.dump(output_data, f, indent=2)

print("Route data extracted with coordinates!")
print(f"Route 1: {output_data['summary']['total_stops_route_1']} stops, {output_data['summary']['total_students_route_1']} students")
print(f"Route 2: {output_data['summary']['total_stops_route_2']} stops, {output_data['summary']['total_students_route_2']} students")
print(f"Stops with coordinates: {output_data['summary']['stops_with_coordinates']}")
