#!/usr/bin/env python3
"""
Display hybrid optimization results with enhanced formatting
"""
import json
from pathlib import Path

def calculate_route_time_from_matrix(stops):
    """Calculate route time using travel matrix"""
    try:
        with open('travel_matrix.json', 'r') as f:
            matrix_data = json.load(f)
        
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
                total_time += 600  # 10 minutes default
        
        return total_time / 60  # Convert to minutes
    except:
        return 0

def display_hybrid_results():
    """Display hybrid optimization results"""
    
    # Try to load hybrid results, fallback to other files
    result_files = [
        'hybrid_optimization_results.json',
        'optimization_results.json',
        'balanced_results.json',
        'optimized_existing_routes.json'
    ]
    
    data = None
    used_file = None
    
    for file in result_files:
        if Path(file).exists():
            with open(file, 'r') as f:
                data = json.load(f)
            used_file = file
            break
    
    if not data:
        print("❌ No result files found!")
        return
    
    print("🚀 Hybrid Bus Route Optimization Results")
    print("=" * 60)
    
    # Display optimization info
    opt_info = data.get('optimization_info', {})
    if opt_info:
        print(f"🔧 Optimization Method: {opt_info.get('primary_method', 'Standard')}")
        print(f"📍 Geographic Correction: {'✅' if opt_info.get('geographic_correction') else '❌'}")
        print(f"🔄 Hybrid Approach: {'✅' if opt_info.get('hybrid_approach') else '❌'}")
        print()
    
    # Display summary
    summary = data.get('summary', {})
    print(f"📊 SOLUTION SUMMARY")
    print(f"   Source: {used_file}")
    print(f"   Buses used: {summary.get('total_buses_used', 'N/A')}")
    print(f"   Students served: {summary.get('total_students_served', 'N/A')}")
    
    if 'total_time_minutes' in summary:
        print(f"   Total time: {summary['total_time_minutes']:.0f} minutes")
    if 'routes_within_90min' in summary:
        print(f"   Routes under 90min: {summary['routes_within_90min']}/15")
    
    print(f"\n🚌 ROUTE DETAILS")
    print("=" * 60)
    
    total_calculated_time = 0
    
    for route in data['routes']:
        # Get route info
        bus_id = route.get('bus_id', 'Unknown')
        students = route.get('students_served', 0)
        
        # Calculate time if not provided
        if 'total_time_minutes' in route:
            time_min = route['total_time_minutes']
        else:
            time_min = calculate_route_time_from_matrix(route['stops'])
        
        total_calculated_time += time_min
        
        # Get capacity info
        capacity_util = route.get('capacity_utilization', 0)
        if capacity_util:
            capacity_str = f"{capacity_util:.1%} capacity"
        else:
            bus_capacity = route.get('bus_capacity', students)
            capacity_str = f"{bus_capacity} capacity"
        
        print(f"\n{bus_id}: {students} students, {time_min:.0f} min, {capacity_str}")
        
        # Format route with BVRITH prefix
        stops_with_students = [stop for stop in route['stops'] if stop['students'] > 0]
        if stops_with_students:
            stop_names = [stop['stop'] for stop in stops_with_students]
            route_str = "BVRITH → " + " → ".join(stop_names)
            
            # Handle long routes
            if len(route_str) > 80:
                words = route_str.split(" → ")
                line = "      Route: "
                for i, word in enumerate(words):
                    if len(line + word) > 80 and i > 0:
                        print(line)
                        line = "             " + word
                    else:
                        if i > 0:
                            line += " → " + word
                        else:
                            line += word
                print(line)
            else:
                print(f"      Route: {route_str}")
    
    print(f"\n✅ Hybrid Optimization Complete!")
    if total_calculated_time > 0:
        print(f"📊 Total calculated time: {total_calculated_time:.0f} minutes")

if __name__ == "__main__":
    display_hybrid_results()
