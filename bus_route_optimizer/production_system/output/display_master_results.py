#!/usr/bin/env python3
"""
Master Results Display - Best of all display approaches
Combines: display_with_time.py + show_optimized_routes.py + enhanced formatting
"""

import json
from pathlib import Path

def calculate_route_times(solution):
    """Calculate travel times using travel matrix"""
    try:
        with open('travel_matrix.json', 'r') as f:
            matrix_data = json.load(f)
        
        locations = matrix_data['locations']
        distance_matrix = matrix_data['distance_matrix']
        
        for route in solution['routes']:
            total_time = 0
            stops = route['stops']
            
            for i in range(len(stops) - 1):
                from_stop = stops[i]['stop']
                to_stop = stops[i + 1]['stop']
                
                try:
                    from_idx = locations.index(from_stop)
                    to_idx = locations.index(to_stop)
                    total_time += distance_matrix[from_idx][to_idx]
                except ValueError:
                    total_time += 600  # 10 min default
            
            route['calculated_time_minutes'] = total_time / 60
        
        return solution
    except Exception as e:
        print(f"⚠️  Could not calculate times: {e}")
        return solution

def display_master_results():
    """Display master optimization results with all enhancements"""
    
    # Try to load master results, fallback to other files
    result_files = [
        'master_optimization_results.json',
        'hybrid_optimization_results.json', 
        'balanced_results.json',
        'optimized_existing_routes.json',
        'optimization_results.json'
    ]
    
    solution = None
    used_file = None
    
    for file in result_files:
        if Path(file).exists():
            with open(file, 'r') as f:
                solution = json.load(f)
            used_file = file
            break
    
    if not solution:
        print("❌ No result files found!")
        return
    
    # Calculate times if not present
    solution = calculate_route_times(solution)
    
    print("🏆 MASTER BUS ROUTE OPTIMIZATION RESULTS")
    print("=" * 70)
    
    # Show optimization method info
    master_info = solution.get('master_solver_info', {})
    if master_info:
        methods = master_info.get('methods_tried', [])
        print(f"🔧 Optimization Methods: {', '.join(methods)}")
        print(f"📊 Selection Criteria: {master_info.get('selection_criteria', 'Best available')}")
        print()
    
    # Display comprehensive summary
    summary = solution.get('summary', {})
    print(f"📈 SOLUTION SUMMARY")
    print(f"   Source File: {used_file}")
    print(f"   Students Served: {summary.get('total_students_served', 'N/A')}")
    print(f"   Buses Used: {summary.get('total_buses_used', 'N/A')}")
    
    if 'total_time_minutes' in summary:
        print(f"   Total System Time: {summary['total_time_minutes']:.0f} minutes")
    if 'routes_within_90min' in summary:
        print(f"   Routes Under 90min: {summary['routes_within_90min']}/15")
    if 'average_capacity_utilization' in summary:
        print(f"   Average Capacity: {summary['average_capacity_utilization']:.1%}")
    
    print(f"\n🚌 DETAILED ROUTE ANALYSIS")
    print("=" * 70)
    
    total_calculated_time = 0
    routes_over_90min = 0
    
    for i, route in enumerate(solution['routes'], 1):
        # Get route information
        bus_id = route.get('bus_id', f'Route_{i}')
        students = route.get('students_served', 0)
        
        # Get time (calculated or provided)
        time_min = route.get('calculated_time_minutes', 
                           route.get('total_time_minutes', 0))
        total_calculated_time += time_min
        
        if time_min > 90:
            routes_over_90min += 1
            time_status = "⚠️"
        else:
            time_status = "✅"
        
        # Get capacity information
        capacity_util = route.get('capacity_utilization', 0)
        bus_capacity = route.get('bus_capacity', students)
        
        print(f"\n{bus_id}: {students} students, {time_min:.0f} min {time_status}, {bus_capacity} capacity")
        
        # Format route with BVRITH prefix and clean display
        stops_with_students = [stop for stop in route['stops'] if stop.get('students', 0) > 0]
        if stops_with_students:
            stop_names = [stop['stop'] for stop in stops_with_students]
            route_str = "BVRITH → " + " → ".join(stop_names)
            
            # Handle long routes with intelligent wrapping
            if len(route_str) > 85:
                words = route_str.split(" → ")
                current_line = "      Route: "
                
                for j, word in enumerate(words):
                    if len(current_line + " → " + word) > 85 and j > 0:
                        print(current_line)
                        current_line = "             " + word
                    else:
                        if j > 0:
                            current_line += " → " + word
                        else:
                            current_line += word
                
                if current_line.strip():
                    print(current_line)
            else:
                print(f"      Route: {route_str}")
        
        # Show optimization method if available
        optimization = route.get('optimization', route.get('route_type', ''))
        if optimization:
            print(f"      Method: {optimization}")
    
    # Final summary
    print(f"\n📊 PERFORMANCE ANALYSIS")
    print("=" * 70)
    print(f"✅ Total Routes: {len(solution['routes'])}")
    print(f"✅ Total Students: {summary.get('total_students_served', 'N/A')}")
    print(f"⏱️  Total Calculated Time: {total_calculated_time:.0f} minutes")
    print(f"⚠️  Routes Over 90min: {routes_over_90min}/{len(solution['routes'])}")
    
    # Efficiency metrics
    if summary.get('total_students_served', 0) > 0:
        avg_students_per_route = summary['total_students_served'] / len(solution['routes'])
        print(f"📈 Average Students/Route: {avg_students_per_route:.1f}")
    
    if total_calculated_time > 0:
        avg_time_per_route = total_calculated_time / len(solution['routes'])
        print(f"📈 Average Time/Route: {avg_time_per_route:.1f} minutes")
    
    print(f"\n🎯 MASTER OPTIMIZATION COMPLETE!")
    print(f"💾 Results available in: {used_file}")

if __name__ == "__main__":
    display_master_results()
