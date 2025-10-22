#!/usr/bin/env python3
import json
from datetime import datetime
import pandas as pd
import csv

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

def get_original_route_time(route_index, original_data, matrix_data):
    """Get the original time for a specific route"""
    if route_index < len(original_data['routes']):
        return calculate_route_time(original_data['routes'][route_index]['stops'], matrix_data)
    return 0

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

with open('optimization_results.json.backup', 'r') as f:
    original_data = json.load(f)

with open('travel_matrix.json', 'r') as f:
    matrix_data = json.load(f)

student_df = load_student_data()

# Calculate times
optimized_total_time = 0
original_total_time = 0

for route in optimized_data['routes']:
    optimized_total_time += calculate_route_time(route['stops'], matrix_data)

for route in original_data['routes']:
    original_total_time += calculate_route_time(route['stops'], matrix_data)

time_saved = original_total_time - optimized_total_time
time_saved_percent = (time_saved / original_total_time) * 100

# Display results and prepare CSV data
current_time = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
csv_data = []

print("🚌 Bus Route Optimization System")
print("=" * 60)
print(f"📅 Generated on: {current_time}")
print("=" * 60)

print("📊 OPTIMIZATION SUMMARY")
print("=" * 60)
print(f"   Buses used: {optimized_data['summary']['total_buses_used']}")
print(f"   Students served: {optimized_data['summary']['total_students_served']}")
print(f"   Optimized total time: {optimized_total_time:.0f} minutes")
print(f"   Original total time: {original_total_time:.0f} minutes")
print(f"   ⏱️  Time saved: {time_saved:.0f} minutes ({time_saved_percent:.1f}% reduction)")

print(f"\n🚌 DETAILED ROUTE ANALYSIS")
print("=" * 60)

for i, route in enumerate(optimized_data['routes'], 1):
    stops_with_students = [stop for stop in route['stops'] if stop['students'] > 0]
    students = route['students_served']
    capacity = route['bus_capacity']
    
    # Calculate optimized time for this route
    optimized_route_time = calculate_route_time(route['stops'], matrix_data)
    
    # Get original time for this route
    original_route_time = get_original_route_time(i-1, original_data, matrix_data)
    
    # Calculate time saved for this route
    route_time_saved = original_route_time - optimized_route_time
    
    print(f"\n{route['bus_id']}: {students} students, {capacity} capacity")
    print(f"      ⏱️  Before: {original_route_time:.0f} min → After: {optimized_route_time:.0f} min (Saved: {route_time_saved:.0f} min)")
    
    # Show route
    stop_names = [stop['stop'] for stop in stops_with_students]
    route_str = "BVRITH → " + " → ".join(stop_names)
    print(f"      Route: {route_str}")
    
    # Show student boarding details
    print(f"      👥 Student Boarding Details:")
    for stop in stops_with_students:
        if stop['students'] > 0:
            students_at_stop = get_students_for_stop(student_df, i, stop['stop'])
            print(f"         📍 {stop['stop']}: {stop['students']} students")
            for student in students_at_stop:  # Show all students
                print(f"            • {student['name']} ({student['roll_no']})")
                csv_data.append({
                    'Bus_ID': route['bus_id'],
                    'Stop_Name': stop['stop'],
                    'Student_Name': student['name'],
                    'Roll_Number': student['roll_no'],
                    'Route_Original_Time': f"{original_route_time:.0f}",
                    'Route_Optimized_Time': f"{optimized_route_time:.0f}",
                    'Time_Saved': f"{route_time_saved:.0f}"
                })

print(f"\n✅ Optimization Complete!")
print("=" * 60)

# Save to CSV
with open('detailed_route_output.csv', 'w', newline='', encoding='utf-8') as csvfile:
    fieldnames = ['Bus_ID', 'Stop_Name', 'Student_Name', 'Roll_Number', 'Route_Original_Time', 'Route_Optimized_Time', 'Time_Saved']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(csv_data)

print(f"📄 Output saved to: detailed_route_output.csv")
