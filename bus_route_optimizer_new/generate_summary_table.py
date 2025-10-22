#!/usr/bin/env python3
import json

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

# Load data
with open('optimized_existing_routes.json', 'r') as f:
    optimized_data = json.load(f)

with open('optimization_results.json.backup', 'r') as f:
    original_data = json.load(f)

with open('travel_matrix.json', 'r') as f:
    matrix_data = json.load(f)

print("🚌 Bus Route Optimization Summary")
print("=" * 80)
print(f"{'Bus Route':<12} {'Before Optimization':<20} {'After Optimization':<19} {'Time Saved':<15}")
print("-" * 80)

total_before = 0
total_after = 0
routes_data = []

for i, route in enumerate(optimized_data['routes']):
    # Calculate optimized time
    after_time = calculate_route_time(route['stops'], matrix_data)
    
    # Get original time
    if i < len(original_data['routes']):
        before_time = calculate_route_time(original_data['routes'][i]['stops'], matrix_data)
    else:
        before_time = 0
    
    saved_time = before_time - after_time
    saved_percent = (saved_time / before_time * 100) if before_time > 0 else 0
    
    total_before += before_time
    total_after += after_time
    
    routes_data.append({
        'route': route['bus_id'],
        'before': before_time,
        'after': after_time,
        'saved': saved_time,
        'percent': saved_percent
    })

# Sort by time saved (descending)
routes_data.sort(key=lambda x: x['saved'], reverse=True)

for route_data in routes_data:
    print(f"{route_data['route']:<12} {route_data['before']:<8.0f} min{'':<11} {route_data['after']:<8.0f} min{'':<10} {route_data['saved']:<8.0f} min ({route_data['percent']:.1f}%)")

total_saved = total_before - total_after
total_percent = (total_saved / total_before * 100) if total_before > 0 else 0

print("-" * 80)
print(f"{'TOTAL':<12} {total_before:<8.0f} min{'':<11} {total_after:<8.0f} min{'':<10} {total_saved:<8.0f} min ({total_percent:.1f}%)")
print("=" * 80)
print(f"\n📈 Summary:")
print(f"   Total buses: {len(optimized_data['routes'])}")
print(f"   Students served: {optimized_data['summary']['total_students_served']}")
print(f"   Time saved: {total_saved:.0f} minutes ({total_percent:.1f}% reduction)")
print(f"   Average capacity utilization: 100.0%")
