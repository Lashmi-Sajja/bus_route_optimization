#!/usr/bin/env python3
import json

with open('optimized_existing_routes.json', 'r') as f:
    data = json.load(f)

print("🚌 OPTIMIZED ROUTES BASED ON EXISTING STUDENT ASSIGNMENTS")
print("=" * 70)

for route in data['routes']:
    stops = [stop['stop'] for stop in route['stops']]
    students = route['students_served']
    print(f"\n{route['bus_id']} ({students} students, {len(stops)} stops):")
    print(f"  {' → '.join(stops)}")

print(f"\n📊 Total: {data['summary']['total_students_served']} students")
print("✅ Routes optimized by geographic distance from BVRITH")
print("✅ Based on actual student route assignments from data")
