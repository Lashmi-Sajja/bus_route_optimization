#!/usr/bin/env python3
import json

with open('correct_routes.json', 'r') as f:
    data = json.load(f)

print("🚌 ALL 15 ROUTES (587 Students, 156 Stops)")
print("=" * 60)

for route in data['routes']:
    stops = [stop['stop'] for stop in route['stops']]
    students = route['students_served']
    print(f"\n{route['bus_id']} ({students} students):")
    print(f"  {' → '.join(stops)}")

print(f"\n📊 Total: {data['summary']['total_students_served']} students, {data['summary']['total_stops_covered']} stops")
