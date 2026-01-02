"""Generate detailed optimization reports"""
import json
import pandas as pd
from datetime import datetime
from pathlib import Path

def load_student_data():
    """Load student data to map students to stops"""
    try:
        df = pd.read_csv('data/student_data.csv')
        return df
    except:
        return pd.DataFrame()

def calculate_route_time(stops, matrix_data):
    """Calculate total time for a route"""
    if not matrix_data:
        return len(stops) * 8  # 8 minutes per stop estimate
        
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
    if student_df.empty:
        return []
    
    # Clean stop name for matching
    stop_key = stop_name.upper().replace("'", "").replace('"', '').strip()
    
    # Filter by route first
    route_students = student_df[student_df['route'] == route_num]
    
    # Try exact match first
    exact_match = route_students[route_students['halt'].str.upper().str.strip() == stop_key]
    if not exact_match.empty:
        return exact_match[['name', 'roll_no']].to_dict('records')
    
    # Try partial match - check if stop name contains any part of halt name or vice versa
    partial_matches = []
    for _, student in route_students.iterrows():
        halt_name = str(student['halt']).upper().strip()
        # Check if either name contains the other (partial matching)
        if stop_key in halt_name or halt_name in stop_key:
            partial_matches.append({
                'name': student['name'],
                'roll_no': student['roll_no']
            })
    
    if partial_matches:
        return partial_matches
    
    # If no matches found, try broader matching by first word
    stop_words = stop_key.split()
    if stop_words:
        first_word = stop_words[0]
        broad_match = route_students[
            route_students['halt'].str.upper().str.contains(first_word, case=False, na=False, regex=False)
        ]
        if not broad_match.empty:
            return broad_match[['name', 'roll_no']].to_dict('records')
    
    return []

def generate_detailed_report(optimization_data):
    """Generate detailed text report from optimization results"""
    
    # Load travel matrix if available
    matrix_data = None
    try:
        with open('data/travel_matrix.json', 'r') as f:
            matrix_data = json.load(f)
    except:
        pass

    student_df = load_student_data()

    # Calculate times
    total_optimized_time = 0
    routes = optimization_data.get('routes', [])
    summary = optimization_data.get('summary', {})

    for route in routes:
        total_optimized_time += calculate_route_time(route['stops'], matrix_data)

    # Generate detailed report
    current_time = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")

    report_content = f"""🚌 Bus Route Optimization System - Detailed Report
============================================================
📅 Generated on: {current_time}
============================================================

📊 OPTIMIZATION SUMMARY
============================================================
   Buses used: {summary.get('total_buses_used', 0)}
   Students served: {summary.get('total_students_served', 0)}
   Total optimized time: {total_optimized_time:.0f} minutes
   Average capacity utilization: {summary.get('average_capacity_utilization', 0):.1%}

🚌 DETAILED ROUTE ANALYSIS
============================================================

"""

    for i, route in enumerate(routes, 1):
        stops_with_students = [stop for stop in route['stops'] if stop['students'] > 0]
        students = route['students_served']
        capacity = route.get('bus_capacity', 50)
        
        route_time = calculate_route_time(route['stops'], matrix_data)
        
        report_content += f"\n{route['bus_id']}: {students} students, {route_time:.0f} min, {capacity} capacity\n"
        
        # Format route nicely - add BVRITH at start
        stop_names = [stop['stop'] for stop in stops_with_students]
        route_str = "BVRITH → " + " → ".join(stop_names)
        
        # Handle long routes with line wrapping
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
                
                if students_at_stop:
                    for student in students_at_stop:  # Show ALL students
                        name = student.get('name', 'N/A')
                        roll_no = student.get('roll_no', 'N/A')
                        report_content += f"            • {name} ({roll_no})\n"
                else:
                    # If no student data available, show student count only
                    report_content += f"            • {stop['students']} students boarding at this stop\n"

    report_content += f"\n✅ Optimization Complete!\n"
    report_content += "=" * 60 + "\n"

    # Save to file
    output_file = Path("detailed_optimization_report.txt")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report_content)

    print(f"📄 Detailed report saved to: {output_file}")
    return str(output_file)
