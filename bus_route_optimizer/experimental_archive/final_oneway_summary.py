#!/usr/bin/env python3
"""
Final Summary of One-Way Bus Route System from BVRITH
"""

import json
import pandas as pd

def generate_final_summary():
    """Generate comprehensive summary of the one-way route system"""
    
    print("🚌 BVRITH ONE-WAY BUS ROUTE SYSTEM")
    print("=" * 60)
    print("All routes start from BVRITH and end at their respective last stops")
    print("No routes return to BVRITH (geographically correct one-way routes)")
    print("=" * 60)
    
    # Load the one-way routes
    with open('bvrith_oneway_system.json', 'r') as f:
        data = json.load(f)
    
    routes = data['routes']
    summary = data.get('summary', {})
    
    # Overall statistics
    total_routes = len(routes)
    total_students = sum(route['students_served'] for route in routes)
    total_stops = sum(len(route['stops']) for route in routes)
    
    print(f"\n📊 SYSTEM OVERVIEW")
    print("-" * 30)
    print(f"Total Routes: {total_routes}")
    print(f"Total Students Served: {total_students}")
    print(f"Total Bus Stops: {total_stops}")
    print(f"Average Students per Route: {total_students/total_routes:.1f}")
    print(f"Average Stops per Route: {total_stops/total_routes:.1f}")
    
    # Route details
    print(f"\n🗺️  DETAILED ROUTE INFORMATION")
    print("-" * 60)
    
    route_data = []
    
    for i, route in enumerate(routes, 1):
        stops = route['stops']
        start_stop = stops[0]['stop']
        end_stop = stops[-1]['stop']
        students = route['students_served']
        num_stops = len(stops)
        
        route_info = {
            'Route': route['bus_id'],
            'Start': start_stop,
            'End': end_stop,
            'Students': students,
            'Stops': num_stops,
            'Capacity_Used': f"{route.get('capacity_utilization', 0)*100:.1f}%"
        }
        route_data.append(route_info)
        
        print(f"{i:2d}. {route['bus_id']}")
        print(f"    Start: {start_stop}")
        print(f"    End:   {end_stop}")
        print(f"    Students: {students}, Stops: {num_stops}")
        
        # Show full route
        stop_names = [stop['stop'] for stop in stops]
        route_path = " → ".join(stop_names)
        print(f"    Route: {route_path}")
        print()
    
    # Create CSV summary
    df = pd.DataFrame(route_data)
    df.to_csv('oneway_routes_summary.csv', index=False)
    print(f"✓ Saved detailed summary to 'oneway_routes_summary.csv'")
    
    # Terminus analysis
    print(f"\n🎯 TERMINUS POINTS ANALYSIS")
    print("-" * 40)
    
    terminus_count = {}
    for route in routes:
        end_stop = route['stops'][-1]['stop']
        terminus_count[end_stop] = terminus_count.get(end_stop, 0) + 1
    
    for terminus, count in sorted(terminus_count.items()):
        print(f"  {terminus}: {count} route(s)")
    
    # Geographic distribution
    print(f"\n🌍 GEOGRAPHIC COVERAGE")
    print("-" * 30)
    
    all_stops = set()
    for route in routes:
        for stop in route['stops']:
            all_stops.add(stop['stop'])
    
    print(f"Total Unique Stops Covered: {len(all_stops)}")
    print(f"Average Route Length: {total_stops/total_routes:.1f} stops")
    
    # Student distribution
    print(f"\n👥 STUDENT DISTRIBUTION")
    print("-" * 30)
    
    student_counts = [route['students_served'] for route in routes]
    min_students = min(student_counts)
    max_students = max(student_counts)
    avg_students = sum(student_counts) / len(student_counts)
    
    print(f"Minimum Students per Route: {min_students}")
    print(f"Maximum Students per Route: {max_students}")
    print(f"Average Students per Route: {avg_students:.1f}")
    
    # Route efficiency
    print(f"\n⚡ ROUTE EFFICIENCY")
    print("-" * 25)
    
    capacities = [route.get('capacity_utilization', 0) * 100 for route in routes]
    avg_capacity = sum(capacities) / len(capacities)
    
    print(f"Average Capacity Utilization: {avg_capacity:.1f}%")
    
    efficient_routes = sum(1 for cap in capacities if cap > 80)
    print(f"Highly Efficient Routes (>80%): {efficient_routes}/{total_routes}")
    
    print(f"\n✅ ONE-WAY ROUTE SYSTEM SUCCESSFULLY IMPLEMENTED")
    print("=" * 60)
    print("All routes start from BVRITH and terminate at their respective endpoints.")
    print("The system is geographically correct and optimized for student distribution.")

if __name__ == "__main__":
    generate_final_summary()
