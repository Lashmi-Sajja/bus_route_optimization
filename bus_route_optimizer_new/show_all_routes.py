#!/usr/bin/env python3
"""
Display all comprehensive routes
"""

import json

def show_all_routes():
    """Display all routes in readable format"""
    
    with open('comprehensive_routes.json', 'r') as f:
        data = json.load(f)
    
    print("🚌 ALL 15 COMPREHENSIVE BUS ROUTES")
    print("=" * 60)
    
    for route in data['routes']:
        stops = route['stops']
        route_id = route['bus_id']
        students = route['students_served']
        
        print(f"\n{route_id} ({students} students):")
        
        # Create route path
        stop_names = [stop['stop'] for stop in stops]
        route_path = " → ".join(stop_names)
        print(f"  {route_path}")
    
    print(f"\n📊 SUMMARY:")
    print(f"Total Routes: {len(data['routes'])}")
    print(f"Total Students: {data['summary']['total_students_served']}")
    print(f"Total Stops Covered: {data['summary']['total_stops_covered']}")
    print(f"Coverage: {data['summary']['coverage_percentage']}%")

if __name__ == "__main__":
    show_all_routes()
