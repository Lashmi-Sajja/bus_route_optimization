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

# Calculate times
optimized_total_time = 0

for route in optimized_data['routes']:
    optimized_total_time += calculate_route_time(route['stops'], matrix_data)

# Generate detailed report
current_time = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")

report_content = f"""🚌 Bus Route Optimization System - Detailed Report
============================================================
📅 Generated on: {current_time}
============================================================

📊 OPTIMIZATION SUMMARY
============================================================
   Buses used: {optimized_data['summary']['total_buses_used']}
   Students served: {optimized_data['summary']['total_students_served']}
   Total optimized time: {optimized_total_time:.0f} minutes

🚌 DETAILED ROUTE ANALYSIS
============================================================

"""

for i, route in enumerate(optimized_data['routes'], 1):
    stops_with_students = [stop for stop in route['stops'] if stop['students'] > 0]
    students = route['students_served']
    capacity = route['bus_capacity']
    
    route_time = calculate_route_time(route['stops'], matrix_data)
    
    report_content += f"\n{route['bus_id']}: {students} students, {route_time:.0f} min, {capacity} capacity\n"
    
    # Format route nicely - add BVRITH at start
    stop_names = [stop['stop'] for stop in stops_with_students]
    route_str = "BVRITH → " + " → ".join(stop_names)
    
    if len(route_str) > 70:
        words = route_str.split(" → ")
        line = "      Route: "
        for j, word in enumerate(words):
            if len(line + word) > 70 and j > 0:
                report_content += line + "\n"
                line = "             " + word
            else:
                if j > 0:
                    line += " → " + word
                else:
                    line += word
        report_content += line + "\n"
    else:
        report_content += f"      Route: {route_str}\n"
    
    # Show student boarding details
    report_content += f"      👥 Student Boarding Details:\n"
    for stop in stops_with_students:
        if stop['students'] > 0:
            students_at_stop = get_students_for_stop(student_df, i, stop['stop'])
            report_content += f"         📍 {stop['stop']}: {stop['students']} students\n"
            for student in students_at_stop:  # Show ALL students
                report_content += f"            • {student['name']} ({student['roll_no']})\n"

report_content += f"\n✅ Optimization Complete!\n"
report_content += "=" * 60 + "\n"

# Save to file
with open("detailed_optimization_report.txt", 'w', encoding='utf-8') as f:
    f.write(report_content)

print("📄 Detailed report saved to: detailed_optimization_report.txt")
print(f"📊 Total routes: {len(optimized_data['routes'])}")
print(f"👥 Total students: {optimized_data['summary']['total_students_served']}")
print(f"⏱️  Total time: {optimized_total_time:.0f} minutes")
