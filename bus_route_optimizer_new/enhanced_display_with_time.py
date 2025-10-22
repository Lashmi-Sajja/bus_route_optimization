#!/usr/bin/env python3
import json
from datetime import datetime
import pandas as pd

def load_student_data():
    """Load student data to map students to stops"""
    df = pd.read_csv('student_data.csv')
    return df

def calculate_route_time(stops, matrix_data):
    """Calculate total time for a route"""
    locations = matrix_data['locations']
    distance_matrix = matrix_data['distance_matrix']
    
    total_time = 0
    for i in range(len(stops) - 1):
        from_stop = stops[i]['stop']
        to_stop = stops[i + 1]['stop']
        
        try:
            from_idx = locations.index(from_stop)
            to_idx = locations.index(to_stop)
            total_time += distance_matrix[from_idx][to_idx]
        except ValueError:
            total_time += 600  # 10 minutes estimate
    
    return total_time / 60  # Convert to minutes

def get_students_for_stop(student_df, route_num, stop_name):
    """Get list of students boarding at a specific stop"""
    # Clean stop name for matching
    stop_key = stop_name.upper().replace("'", "").replace('"', '')
    
    # Filter by route first
    route_students = student_df[student_df['route'] == route_num]
    
    # Try exact match first, then partial match
    exact_match = route_students[route_students['halt'].str.upper() == stop_key]
    if not exact_match.empty:
        return exact_match[['name', 'roll_no']].to_dict('records')
    
    # Try partial match with first word
    first_word = stop_key.split()[0] if stop_key.split() else stop_key
    partial_match = route_students[
        route_students['halt'].str.upper().str.contains(first_word, case=False, na=False, regex=False)
    ]
    
    return partial_match[['name', 'roll_no']].to_dict('records')

# Load data
with open('optimized_existing_routes.json', 'r') as f:
    optimized_data = json.load(f)

with open('travel_matrix.json', 'r') as f:
    matrix_data = json.load(f)

student_df = load_student_data()

# Calculate total optimized time and capacity utilization
optimized_total_time = 0
total_capacity = 0
total_students = 0

for route in optimized_data['routes']:
    optimized_total_time += calculate_route_time(route['stops'], matrix_data)
    total_capacity += route['bus_capacity']
    total_students += route['students_served']

avg_capacity_utilization = total_students / total_capacity if total_capacity > 0 else 0

# Display results matching detailed_optimization_report.txt format
current_time = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")

print("🚌 Bus Route Optimization System - Detailed Report")
print("=" * 60)
print(f"📅 Generated on: {current_time}")
print("=" * 60)

print()
print("📊 OPTIMIZATION SUMMARY")
print("=" * 60)
print(f"   Buses used: {optimized_data['summary']['total_buses_used']}")
print(f"   Students served: {optimized_data['summary']['total_students_served']}")
print(f"   Total optimized time: {optimized_total_time:.0f} minutes")
print(f"   Average capacity utilization: {avg_capacity_utilization:.1%}")

print(f"\n🚌 DETAILED ROUTE ANALYSIS")
print("=" * 60)
print()
print()

for i, route in enumerate(optimized_data['routes'], 1):
    stops_with_students = [stop for stop in route['stops'] if stop['students'] > 0]
    students = route['students_served']
    capacity = route['bus_capacity']
    
    # Calculate optimized time for this route
    optimized_route_time = calculate_route_time(route['stops'], matrix_data)
    
    print(f"{route['bus_id']}: {students} students, {optimized_route_time:.0f} min, {capacity} capacity")
    
    # Show route with line breaks for long routes
    stop_names = [stop['stop'] for stop in stops_with_students]
    route_str = "BVRITH → " + " → ".join(stop_names)
    
    if len(route_str) > 70:
        words = route_str.split(" → ")
        line = "      Route: "
        for j, word in enumerate(words):
            if len(line + word) > 70 and j > 0:
                print(line)
                line = "             " + word
            else:
                if j > 0:
                    line += " → " + word
                else:
                    line += word
        print(line)
    else:
        print(f"      Route: {route_str}")
    
    # Show student boarding details
    print(f"      👥 Student Boarding Details:")
    for stop in stops_with_students:
        if stop['students'] > 0:
            students_at_stop = get_students_for_stop(student_df, i, stop['stop'])
            print(f"         📍 {stop['stop']}: {stop['students']} students")
            
            if students_at_stop:
                # Show actual student names if found
                for student in students_at_stop:
                    print(f"            • {student['name']} ({student['roll_no']})")
            else:
                # Show generic message if no specific students found
                print(f"            • {stop['students']} students boarding at this stop")
    print()

print(f"✅ Optimization Complete!")
print("=" * 60)
