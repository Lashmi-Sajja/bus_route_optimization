#!/usr/bin/env python3
"""
Generate evening drop-off routes using actual student route assignments from student_data.csv
"""

import pandas as pd
import json
import os

def create_correct_evening_routes():
    """Create evening routes respecting existing student assignments."""
    
    # Load student data
    students_df = pd.read_csv("data_foundation/student_data.csv")
    
    # Group by route
    route_groups = students_df.groupby('route')
    
    output = {
        'scenario': 'Evening Drop-off from College Campus',
        'time_window': '5:30 PM - 8:00 PM',
        'total_students': len(students_df),
        'total_routes': len(route_groups),
        'routes': {}
    }
    
    print("Creating Evening Drop-off Routes")
    print("=" * 40)
    print(f"Total students: {len(students_df)}")
    print(f"Total routes: {len(route_groups)}")
    
    total_capacity_needed = 0
    
    for route_id, group in route_groups:
        # Get stops and student counts for this route
        stops_in_route = group['halt'].value_counts().sort_values(ascending=False)
        total_students = len(group)
        
        # Calculate bus capacity needed (assuming 40-seat buses)
        buses_needed = (total_students + 39) // 40  # Round up
        total_capacity_needed += buses_needed
        
        # Create route data
        route_stops = []
        
        # Start at college with full load
        route_stops.append({
            'stop_name': 'College Campus',
            'students_dropped': 0,
            'students_remaining': total_students,
            'action': 'START - All students board'
        })
        
        # Add each stop with drop-offs
        remaining = total_students
        for stop_name, student_count in stops_in_route.items():
            remaining -= student_count
            route_stops.append({
                'stop_name': stop_name,
                'students_dropped': int(student_count),
                'students_remaining': remaining,
                'action': f'DROP {student_count} students'
            })
        
        output['routes'][f'route_{route_id}'] = {
            'route_id': int(route_id),
            'total_students': total_students,
            'buses_needed': buses_needed,
            'stops_count': len(stops_in_route),
            'stops': route_stops,
            'major_stops': list(stops_in_route.head(3).index.tolist())  # Top 3 stops
        }
        
        print(f"\nRoute {route_id}: {total_students} students, {len(stops_in_route)} stops, {buses_needed} bus(es) needed")
        print(f"  Major stops: {', '.join(stops_in_route.head(3).index.tolist())}")
    
    # Add summary
    output['summary'] = {
        'total_buses_needed': total_capacity_needed,
        'average_students_per_route': len(students_df) / len(route_groups),
        'capacity_utilization': len(students_df) / (total_capacity_needed * 40) * 100
    }
    
    print(f"\n=== SUMMARY ===")
    print(f"Total buses needed: {total_capacity_needed}")
    print(f"Average students per route: {len(students_df) / len(route_groups):.1f}")
    print(f"Capacity utilization: {len(students_df) / (total_capacity_needed * 40) * 100:.1f}%")
    
    # Save results
    os.makedirs("Algorithms/MILP/output", exist_ok=True)
    output_path = "Algorithms/MILP/output/correct_evening_routes.json"
    
    with open(output_path, 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"\nCorrect evening routes saved to: {output_path}")
    
    return output

def create_route_summary():
    """Create a readable summary of the routes."""
    
    students_df = pd.read_csv("data_foundation/student_data.csv")
    route_groups = students_df.groupby('route')
    
    summary_lines = []
    summary_lines.append("# Correct Evening Drop-off Routes")
    summary_lines.append("## Based on Actual Student Assignments")
    summary_lines.append("")
    summary_lines.append(f"**Total Students:** {len(students_df)}")
    summary_lines.append(f"**Total Routes:** {len(route_groups)}")
    summary_lines.append(f"**Time Window:** 5:30 PM - 8:00 PM")
    summary_lines.append("")
    
    for route_id, group in route_groups:
        stops_in_route = group['halt'].value_counts().sort_values(ascending=False)
        total_students = len(group)
        buses_needed = (total_students + 39) // 40
        
        summary_lines.append(f"### Route {route_id}")
        summary_lines.append(f"- **Students:** {total_students}")
        summary_lines.append(f"- **Buses needed:** {buses_needed}")
        summary_lines.append(f"- **Stops:** {len(stops_in_route)}")
        summary_lines.append("")
        summary_lines.append("**Stop-wise breakdown:**")
        
        for stop_name, count in stops_in_route.items():
            summary_lines.append(f"- {stop_name}: {count} students")
        
        summary_lines.append("")
    
    # Save summary
    summary_path = "Algorithms/MILP/output/correct_routes_summary.md"
    with open(summary_path, 'w') as f:
        f.write('\n'.join(summary_lines))
    
    print(f"Route summary saved to: {summary_path}")

if __name__ == "__main__":
    create_correct_evening_routes()
    create_route_summary()
