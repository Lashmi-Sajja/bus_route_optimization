#!/usr/bin/env python3
import json
import pandas as pd

# Load data
student_df = pd.read_csv('student_data.csv')
with open('optimized_existing_routes.json', 'r') as f:
    routes_data = json.load(f)

print("🔍 Student Assignment Verification")
print("=" * 50)

# Total students in CSV
total_students_csv = len(student_df)
print(f"📊 Total students in CSV: {total_students_csv}")

# Total students served according to optimization
total_served = routes_data['summary']['total_students_served']
print(f"🚌 Students served by optimization: {total_served}")

# Count students by route in CSV
students_by_route = student_df['route'].value_counts().sort_index()
print(f"\n📋 Students by route in CSV:")
for route, count in students_by_route.items():
    print(f"   Route {route}: {count} students")

# Count students by route in optimization
print(f"\n🚌 Students by route in optimization:")
route_totals = {}
for route in routes_data['routes']:
    route_num = int(route['bus_id'].split('_')[1])
    students_served = route['students_served']
    route_totals[route_num] = students_served
    print(f"   Route {route_num}: {students_served} students")

# Compare totals
print(f"\n🔍 Route-wise comparison:")
all_routes = set(students_by_route.index) | set(route_totals.keys())
total_csv_check = 0
total_opt_check = 0

for route in sorted(all_routes):
    csv_count = students_by_route.get(route, 0)
    opt_count = route_totals.get(route, 0)
    total_csv_check += csv_count
    total_opt_check += opt_count
    
    status = "✅" if csv_count == opt_count else "❌"
    print(f"   Route {route}: CSV={csv_count}, Optimization={opt_count} {status}")

print(f"\n📊 Summary:")
print(f"   Total in CSV: {total_csv_check}")
print(f"   Total in optimization: {total_opt_check}")
print(f"   Match: {'✅ YES' if total_csv_check == total_opt_check else '❌ NO'}")

# Check for unassigned students
if total_csv_check != total_opt_check:
    print(f"\n⚠️  Discrepancy detected!")
    print(f"   Difference: {abs(total_csv_check - total_opt_check)} students")
