#!/usr/bin/env python3
import json

with open('fixed_endpoint_routes.json', 'r') as f:
    data = json.load(f)

print("🚌 ALL 15 ROUTES WITH FIXED ENDPOINTS")
print("=" * 60)

for route in data['routes']:
    stops = [stop['stop'] for stop in route['stops']]
    students = route['students_served']
    print(f"\n{route['bus_id']} ({students} students):")
    print(f"  {' → '.join(stops)}")

print(f"\n📊 Total: {data['summary']['total_students_served']} students")
