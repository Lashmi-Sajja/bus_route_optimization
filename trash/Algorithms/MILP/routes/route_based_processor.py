#!/usr/bin/env python3
"""
Route-based processor that respects existing route assignments from student_data.csv
"""

import pandas as pd
import json
import os

def process_route_based_data():
    """Process data respecting existing route assignments."""
    
    # Load student data
    students_df = pd.read_csv("data_foundation/student_data.csv")
    
    print("Analyzing existing route assignments...")
    print(f"Total students: {len(students_df)}")
    
    # Group by route
    route_groups = students_df.groupby('route')
    
    print(f"Number of routes: {len(route_groups)}")
    print("\nRoute breakdown:")
    
    route_summary = []
    for route_id, group in route_groups:
        stops_in_route = group['halt'].value_counts()
        total_students = len(group)
        unique_stops = len(stops_in_route)
        
        print(f"\nRoute {route_id}: {total_students} students, {unique_stops} stops")
        for stop, count in stops_in_route.items():
            print(f"  - {stop}: {count} students")
        
        route_summary.append({
            'route_id': route_id,
            'total_students': total_students,
            'stops': stops_in_route.to_dict(),
            'unique_stops': unique_stops
        })
    
    # Create route-based output
    output = {
        'total_students': len(students_df),
        'total_routes': len(route_groups),
        'routes': {}
    }
    
    for route_id, group in route_groups:
        stops_data = []
        
        # Add college as starting point
        stops_data.append({
            'stop_name': 'College Campus',
            'students_dropped': 0,
            'cumulative_load': len(group)
        })
        
        # Add stops in this route
        stops_in_route = group['halt'].value_counts()
        cumulative = len(group)
        
        for stop, count in stops_in_route.items():
            cumulative -= count
            stops_data.append({
                'stop_name': stop,
                'students_dropped': int(count),
                'cumulative_load': cumulative
            })
        
        output['routes'][f'route_{route_id}'] = {
            'stops': stops_data,
            'total_students': len(group),
            'capacity_needed': len(group)
        }
    
    # Save results
    os.makedirs("Algorithms/MILP/output", exist_ok=True)
    with open("Algorithms/MILP/output/route_based_analysis.json", 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"\nRoute analysis saved to: Algorithms/MILP/output/route_based_analysis.json")
    
    return output

if __name__ == "__main__":
    process_route_based_data()
