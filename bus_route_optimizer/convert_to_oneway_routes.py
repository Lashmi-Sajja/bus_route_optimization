#!/usr/bin/env python3
"""
Convert circular routes to one-way routes starting from BVRITH and ending at last stop
"""

import json

def convert_to_oneway_routes():
    """Convert existing circular routes to one-way routes"""
    
    # Load existing routes
    with open('final_corrected_routes.json', 'r') as f:
        data = json.load(f)
    
    # Convert each route to one-way
    for route in data['routes']:
        stops = route['stops']
        
        # Remove the last stop if it's BVRITH (making it one-way)
        if len(stops) > 1 and stops[-1]['stop'] == 'BVRITH (COLLEGE CAMPUS)':
            stops.pop()  # Remove the return to BVRITH
        
        # Ensure first stop is BVRITH with 0 students
        if stops[0]['stop'] != 'BVRITH (COLLEGE CAMPUS)':
            stops.insert(0, {'stop': 'BVRITH (COLLEGE CAMPUS)', 'students': 0})
        
        # Update route info
        route['stops'] = stops
        route['route_type'] = 'one_way'
        
        # Recalculate total students (excluding BVRITH)
        total_students = sum(stop['students'] for stop in stops if stop['stop'] != 'BVRITH (COLLEGE CAMPUS)')
        route['students_served'] = total_students
        
        # Update capacity utilization
        if route.get('bus_capacity', 0) > 0:
            route['capacity_utilization'] = total_students / route['bus_capacity']
    
    # Update summary
    data['summary']['route_type'] = 'one_way_from_bvrith'
    data['summary']['description'] = 'All routes start from BVRITH and end at their respective last stops'
    
    # Save the modified routes
    with open('oneway_routes.json', 'w') as f:
        json.dump(data, f, indent=2)
    
    print("✓ Converted routes to one-way format")
    print(f"✓ Total routes: {len(data['routes'])}")
    
    # Print route summary
    for route in data['routes']:
        stops = route['stops']
        start_stop = stops[0]['stop']
        end_stop = stops[-1]['stop']
        print(f"  {route['bus_id']}: {start_stop} → {end_stop} ({route['students_served']} students)")

if __name__ == "__main__":
    convert_to_oneway_routes()
