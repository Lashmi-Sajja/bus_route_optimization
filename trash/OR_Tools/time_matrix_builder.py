#!/usr/bin/env python3
"""
Time Matrix Builder - Person 2 Task
Uses actual GPS coordinates to create realistic travel time matrix
"""

import json
import math

def load_route_data():
    """Load Routes 1 & 2 data with coordinates from route_data.json"""
    with open('route_data.json', 'r') as f:
        data = json.load(f)
    
    route_1_stops = data['routes']['route_1']['stops']
    route_2_stops = data['routes']['route_2']['stops']
    route_1_counts = data['routes']['route_1']['student_counts']
    route_2_counts = data['routes']['route_2']['student_counts']
    route_1_coords = data['routes']['route_1']['coordinates']
    route_2_coords = data['routes']['route_2']['coordinates']
    
    return route_1_stops, route_2_stops, route_1_counts, route_2_counts, route_1_coords, route_2_coords

def get_coordinates(stop_name, route_1_coords, route_2_coords):
    """Get coordinates for a stop from either route"""
    if stop_name in route_1_coords:
        coord = route_1_coords[stop_name]
        lat = float(coord['latitude'])
        lon_str = str(coord['longitude']).replace('a', '')  # Remove 'a' suffix
        lon = float(lon_str)
        return lat, lon
    elif stop_name in route_2_coords:
        coord = route_2_coords[stop_name]
        lat = float(coord['latitude'])
        lon = float(coord['longitude'])
        return lat, lon
    return None, None

def calculate_coordinate_difference(lat1, lon1, lat2, lon2):
    """Calculate coordinate difference to estimate travel complexity"""
    lat_diff = abs(lat1 - lat2)
    lon_diff = abs(lon1 - lon2)
    return lat_diff + lon_diff  # Simple Manhattan distance in degrees

def create_ordered_stops_and_demands(route_1_stops, route_2_stops, route_1_counts, route_2_counts):
    """Create properly ordered stops list and demands array"""
    ordered_stops = ["COLLEGE CAMPUS"]
    demands = [0]
    
    for stop in route_1_stops:
        if stop != "COLLEGE CAMPUS" and stop not in ordered_stops:
            ordered_stops.append(stop)
            demands.append(route_1_counts.get(stop, 0))
    
    for stop in route_2_stops:
        if stop != "COLLEGE CAMPUS" and stop not in ordered_stops:
            ordered_stops.append(stop)
            demands.append(route_2_counts.get(stop, 0))
    
    # Handle shared stops
    for i, stop in enumerate(ordered_stops):
        if i == 0:
            continue
        total_demand = 0
        if stop in route_1_counts:
            total_demand += route_1_counts[stop]
        if stop in route_2_counts:
            total_demand += route_2_counts[stop]
        demands[i] = total_demand
    
    return ordered_stops, demands

def create_coordinate_based_time_matrix(stops, route_1_coords, route_2_coords, route_1_stops, route_2_stops):
    """Create time matrix using actual GPS coordinates"""
    n_stops = len(stops)
    time_matrix = []
    
    # Get all coordinates
    coordinates = {}
    for stop in stops:
        lat, lon = get_coordinates(stop, route_1_coords, route_2_coords)
        coordinates[stop] = (lat, lon)
    
    # Route position mappings
    route_1_pos = {stop: i for i, stop in enumerate(route_1_stops)}
    route_2_pos = {stop: i for i, stop in enumerate(route_2_stops)}
    
    for i in range(n_stops):
        row = []
        stop_i = stops[i]
        lat1, lon1 = coordinates[stop_i]
        
        for j in range(n_stops):
            if i == j:
                row.append(0)
            else:
                stop_j = stops[j]
                lat2, lon2 = coordinates[stop_j]
                
                # Calculate travel time using coordinates and route logic
                travel_time = calculate_realistic_travel_time(
                    stop_i, stop_j, lat1, lon1, lat2, lon2, 
                    route_1_pos, route_2_pos
                )
                row.append(travel_time)
        
        time_matrix.append(row)
    
    return time_matrix

def calculate_realistic_travel_time(stop_i, stop_j, lat1, lon1, lat2, lon2, route_1_pos, route_2_pos):
    """Calculate realistic travel time using coordinates and route awareness"""
    
    # Calculate coordinate difference (complexity indicator)
    coord_diff = calculate_coordinate_difference(lat1, lon1, lat2, lon2)
    
    # Base time from coordinate difference (scaled appropriately)
    base_time = coord_diff * 1000  # Scale factor for minutes
    
    # Route-based adjustments
    both_on_route_1 = stop_i in route_1_pos and stop_j in route_1_pos
    both_on_route_2 = stop_i in route_2_pos and stop_j in route_2_pos
    
    if both_on_route_1:
        pos_diff = abs(route_1_pos[stop_i] - route_1_pos[stop_j])
        if pos_diff == 1:
            return max(4, min(8, base_time))  # Adjacent: 4-8 min
        elif pos_diff <= 3:
            return max(8, min(15, base_time))  # Close: 8-15 min
        else:
            return max(15, min(25, base_time))  # Far: 15-25 min
    
    elif both_on_route_2:
        pos_diff = abs(route_2_pos[stop_i] - route_2_pos[stop_j])
        if pos_diff == 1:
            return max(4, min(8, base_time))  # Adjacent: 4-8 min
        elif pos_diff <= 3:
            return max(8, min(15, base_time))  # Close: 8-15 min
        else:
            return max(15, min(25, base_time))  # Far: 15-25 min
    
    else:
        # Cross-route travel
        shared_stops = ["MIYAPUR", "ALLWYN COLONY X  ROAD", "COLLEGE CAMPUS"]
        if stop_i in shared_stops or stop_j in shared_stops:
            return max(12, min(20, base_time))  # Via shared: 12-20 min
        else:
            return max(20, min(35, base_time))  # Cross-route: 20-35 min

def save_time_matrix(stops, time_matrix, demands):
    """Save coordinate-based time matrix"""
    output = {
        "stops": stops,
        "matrix": time_matrix,
        "demands": demands,
        "depot": 0,
        "vehicle_capacities": [55, 55],
        "num_vehicles": 2,
        "metadata": {
            "total_stops": len(stops),
            "matrix_size": f"{len(stops)}x{len(stops)}",
            "depot_stop": "COLLEGE CAMPUS",
            "total_students": sum(demands),
            "calculation_method": "GPS coordinates + route awareness",
            "time_range": "4-35 minutes based on actual coordinates"
        }
    }
    
    with open('OR_Tools/time_matrix.json', 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"✅ Coordinate-based time matrix saved")
    print(f"📊 Matrix size: {len(stops)}x{len(stops)}")
    print(f"🎓 Total students: {sum(demands)}")
    print(f"🗺️  Using actual GPS coordinates from route_data.json")

def main():
    """Main execution using GPS coordinates"""
    print("🚌 Building Time Matrix using Actual GPS Coordinates...")
    print("📂 Loading route_data.json...")
    
    route_1_stops, route_2_stops, route_1_counts, route_2_counts, route_1_coords, route_2_coords = load_route_data()
    
    print(f"✅ Loaded coordinates for {len(route_1_coords)} Route 1 stops")
    print(f"✅ Loaded coordinates for {len(route_2_coords)} Route 2 stops")
    print(f"📍 Sample coordinate - COLLEGE CAMPUS: {route_1_coords.get('COLLEGE CAMPUS', 'Not found')}")
    
    ordered_stops, demands = create_ordered_stops_and_demands(
        route_1_stops, route_2_stops, route_1_counts, route_2_counts
    )
    
    print(f"📍 Total unique stops: {len(ordered_stops)}")
    
    time_matrix = create_coordinate_based_time_matrix(
        ordered_stops, route_1_coords, route_2_coords, route_1_stops, route_2_stops
    )
    
    save_time_matrix(ordered_stops, time_matrix, demands)
    
    print("✅ Person 2 task completed with GPS coordinates from route_data.json!")

if __name__ == "__main__":
    main()
