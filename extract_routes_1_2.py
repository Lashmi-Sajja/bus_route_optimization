import pandas as pd
import json

# Read route stops data and filter for Routes 1 & 2
route_stops = pd.read_csv('/home/aps/bus_optimisation/route_stops_with_students.csv')
routes_1_2 = route_stops[route_stops['route_id'].isin([1, 2])]

# Read student data and count students per stop
student_data = pd.read_csv('/home/aps/bus_optimisation/data_foundation/student_data.csv')
student_counts = student_data['halt'].value_counts().to_dict()

# Read time matrix data
edge_costs = pd.read_csv('/home/aps/bus_optimisation/data_foundation/filtered_edge_costs.csv')
time_matrix = {}
for _, row in edge_costs.iterrows():
    key = f"{row['node1_name']}-{row['node2_name']}"
    time_matrix[key] = row['travel_time_minutes']

# Create output data structure
output_data = {
    "routes": {
        "route_1": {
            "stops": routes_1_2[routes_1_2['route_id'] == 1]['stop_name'].tolist(),
            "student_counts": {stop: student_counts.get(stop, 0) 
                             for stop in routes_1_2[routes_1_2['route_id'] == 1]['stop_name']}
        },
        "route_2": {
            "stops": routes_1_2[routes_1_2['route_id'] == 2]['stop_name'].tolist(),
            "student_counts": {stop: student_counts.get(stop, 0) 
                             for stop in routes_1_2[routes_1_2['route_id'] == 2]['stop_name']}
        }
    },
    "time_matrix": time_matrix,
    "summary": {
        "total_stops_route_1": len(routes_1_2[routes_1_2['route_id'] == 1]),
        "total_stops_route_2": len(routes_1_2[routes_1_2['route_id'] == 2]),
        "total_students_route_1": sum(routes_1_2[routes_1_2['route_id'] == 1]['student_count']),
        "total_students_route_2": sum(routes_1_2[routes_1_2['route_id'] == 2]['student_count'])
    }
}

# Save to JSON
with open('/home/aps/bus_optimisation/routes_1_2_data.json', 'w') as f:
    json.dump(output_data, f, indent=2)

print("Routes 1 & 2 data extracted successfully!")
print(f"Route 1: {output_data['summary']['total_stops_route_1']} stops, {output_data['summary']['total_students_route_1']} students")
print(f"Route 2: {output_data['summary']['total_stops_route_2']} stops, {output_data['summary']['total_students_route_2']} students")
print(f"Time matrix entries: {len(time_matrix)}")
