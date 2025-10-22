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

print("=" * 80)
print("📊 ROUTE SUMMARY TABLE")
print("=" * 80)
print(f"{'Route':<10} {'Before':<8} {'After':<8} {'Saved':<8} {'Capacity':<10}")
print("-" * 80)

total_before = 0
total_after = 0
total_saved = 0

for i, route in enumerate(optimized_data['routes']):
    # Calculate optimized time
    after_time = calculate_route_time(route['stops'], matrix_data)
    
    # Get original time
    if i < len(original_data['routes']):
        before_time = calculate_route_time(original_data['routes'][i]['stops'], matrix_data)
    else:
        before_time = 0
    
    saved_time = before_time - after_time
    capacity = route['bus_capacity']
    
    total_before += before_time
    total_after += after_time
    total_saved += saved_time
    
    print(f"{route['bus_id']:<10} {before_time:<8.0f} {after_time:<8.0f} {saved_time:<8.0f} {capacity:<10}")

print("-" * 80)
print(f"{'TOTAL':<10} {total_before:<8.0f} {total_after:<8.0f} {total_saved:<8.0f}")
print("=" * 80)
