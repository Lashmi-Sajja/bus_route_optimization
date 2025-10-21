#!/usr/bin/env python3
import json

with open('balanced_results.json', 'r') as f:
    data = json.load(f)

print("🚌 BALANCED ROUTE OPTIMIZATION RESULTS")
print("=" * 70)

summary = data['summary']
print(f"📊 Summary: {summary['total_students_served']} students, {summary['total_buses_used']} buses")
print(f"⏱️  Total time: {summary['total_time_minutes']:.0f} minutes")
print(f"✅ Routes under 90min: {summary['routes_within_90min']}/15")

for route in data['routes']:
    stops = [stop['stop'] for stop in route['stops']]
    students = route['students_served']
    time_min = route['total_time_minutes']
    print(f"\n{route['bus_id']} ({students} students, {time_min:.0f} min):")
    print(f"  {' → '.join(stops)}")

print(f"\n✅ Balanced workload optimization complete")
