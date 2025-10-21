#!/usr/bin/env python3
import json

# Load the routes you want
with open('optimized_existing_routes.json', 'r') as f:
    routes_data = json.load(f)

# Load travel matrix for time calculation
with open('travel_matrix.json', 'r') as f:
    matrix_data = json.load(f)

locations = matrix_data['locations']
distance_matrix = matrix_data['distance_matrix']

def calculate_route_time(stops):
    """Calculate total time for a route"""
    total_time = 0
    for i in range(len(stops) - 1):
        from_stop = stops[i]['stop']
        to_stop = stops[i + 1]['stop']
        
        # Find indices in location list
        try:
            from_idx = locations.index(from_stop)
            to_idx = locations.index(to_stop)
            total_time += distance_matrix[from_idx][to_idx]
        except ValueError:
            # If stop not found, estimate 600 seconds (10 minutes)
            total_time += 600
    
    return total_time / 60  # Convert seconds to minutes

print("🚌 Bus Route Optimization System")
print("=" * 50)
print("📊 SOLUTION SUMMARY")
print("=" * 50)
print(f"   Buses used: {routes_data['summary']['total_buses_used']}")
print(f"   Students served: {routes_data['summary']['total_students_served']}")

print(f"\n🚌 ROUTE DETAILS")
print("=" * 50)

total_system_time = 0

for route in routes_data['routes']:
    stops_with_students = [stop for stop in route['stops'] if stop['students'] > 0]
    students = route['students_served']
    capacity = route['bus_capacity']
    
    # Calculate time for this route
    route_time = calculate_route_time(route['stops'])
    total_system_time += route_time
    
    print(f"\n{route['bus_id']}: {students} students, {route_time:.0f} min, {capacity} capacity")
    
    # Format route nicely - add BVRITH at start
    stop_names = [stop['stop'] for stop in stops_with_students]
    route_str = "BVRITH → " + " → ".join(stop_names)
    
    if len(route_str) > 70:
        words = route_str.split(" → ")
        line = "      Route: "
        for i, word in enumerate(words):
            if len(line + word) > 70 and i > 0:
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

print(f"\n✅ Optimization Complete!")
