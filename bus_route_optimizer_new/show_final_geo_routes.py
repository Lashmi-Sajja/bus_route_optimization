#!/usr/bin/env python3
import json

with open('geo_exact_routes.json', 'r') as f:
    data = json.load(f)

print("🚌 GEOGRAPHICALLY CORRECT ROUTES WITH EXACT ENDPOINTS")
print("=" * 65)

for route in data['routes']:
    stops = [stop['stop'] for stop in route['stops']]
    students = route['students_served']
    print(f"\n{route['bus_id']} ({students} students):")
    print(f"  {' → '.join(stops)}")

print(f"\n📊 Total: {data['summary']['total_students_served']} students across 15 geographically optimized routes")
