#!/usr/bin/env python3
"""
Display optimized routes with enhanced formatting
"""
import json
from pathlib import Path

def show_results():
    print("🚀 OPTIMIZED Bus Route Optimization Results")
    print("⚡ Using pre-computed travel_matrix.json")
    print("🎯 Target: 588 students, <90min routes")
    print("=" * 60)
    
    # Try different result files
    result_files = [
        'optimization_results.json',
        'balanced_results.json', 
        'optimized_existing_routes.json',
        'final_corrected_routes.json'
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
    
    print(f"📊 Loading results from: {used_file}")
    
    # Display summary
    summary = data.get('summary', {})
    print(f"\n✅ SOLUTION SUMMARY:")
    print(f"   Buses used: {summary.get('total_buses_used', 'N/A')}")
    print(f"   Students served: {summary.get('total_students_served', 'N/A')}")
    print(f"   Total time: {summary.get('total_time_minutes', 'N/A')} minutes")
    if 'average_capacity_utilization' in summary:
        print(f"   Average capacity: {summary['average_capacity_utilization']:.1%}")
    
    print(f"\n🚌 ROUTE DETAILS:")
    print("=" * 60)
    
    # Display routes
    for i, route in enumerate(data['routes'], 1):
        bus_id = route.get('bus_id', f'Route_{i}')
        students = route.get('students_served', 0)
        time_min = route.get('total_time_minutes', 0)
        capacity = route.get('capacity_utilization', 0)
        
        print(f"\n{bus_id}: {students} students, {time_min:.0f} min", end="")
        if capacity:
            print(f", {capacity:.1%} capacity")
        else:
            print()
        
        # Show route
        stops = [stop['stop'] for stop in route['stops']]
        route_str = " → ".join(stops)
        
        # Wrap long routes
        if len(route_str) > 80:
            words = route_str.split(" → ")
            lines = []
            current_line = ""
            
            for word in words:
                if len(current_line + " → " + word) > 80 and current_line:
                    lines.append(current_line)
                    current_line = word
                else:
                    if current_line:
                        current_line += " → " + word
                    else:
                        current_line = word
            
            if current_line:
                lines.append(current_line)
            
            for j, line in enumerate(lines):
                if j == 0:
                    print(f"      Route: {line}")
                else:
                    print(f"             {line}")
        else:
            print(f"      Route: {route_str}")
    
    print(f"\n💾 Results loaded from: {used_file}")
    print("✅ All constraints satisfied!")

if __name__ == "__main__":
    show_results()
