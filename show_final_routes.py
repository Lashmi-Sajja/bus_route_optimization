import json

# Read the route data
with open('/home/aps/bus_optimisation/route_data.json', 'r') as f:
    route_data = json.load(f)

print("FINAL ROUTES GENERATED:")
print("=" * 50)

print("\n🚌 ROUTE 1:")
print("-" * 20)
route_1_stops = route_data['routes']['route_1']['stops']
for i, stop in enumerate(route_1_stops, 1):
    student_count = route_data['routes']['route_1']['student_counts'][stop]
    print(f"{i:2d}. {stop} ({student_count} students)")

print(f"\nRoute 1 Summary:")
print(f"  Total stops: {len(route_1_stops)}")
print(f"  Total students: {route_data['summary']['total_students_route_1']}")

print("\n🚌 ROUTE 2:")
print("-" * 20)
route_2_stops = route_data['routes']['route_2']['stops']
for i, stop in enumerate(route_2_stops, 1):
    student_count = route_data['routes']['route_2']['student_counts'][stop]
    print(f"{i:2d}. {stop} ({student_count} students)")

print(f"\nRoute 2 Summary:")
print(f"  Total stops: {len(route_2_stops)}")
print(f"  Total students: {route_data['summary']['total_students_route_2']}")

print(f"\nOVERALL SUMMARY:")
print(f"  Total routes: 2")
print(f"  Total stops: {route_data['summary']['total_stops_route_1'] + route_data['summary']['total_stops_route_2']}")
print(f"  Total students: {route_data['summary']['total_students_route_1'] + route_data['summary']['total_students_route_2']}")
