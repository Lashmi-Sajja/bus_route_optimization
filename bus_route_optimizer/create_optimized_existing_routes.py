#!/usr/bin/env python3
"""
Create optimized routes using existing student route assignments
"""

import pandas as pd
import json
import math

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two points"""
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def create_optimized_existing_routes():
    """Create optimized routes based on existing student assignments"""
    
    # Load student data
    df = pd.read_csv('student_data.csv')
    coords_df = pd.read_csv('locations_with_coords.csv')
    
    bvrith_lat, bvrith_lon = 17.54865, 78.3856
    
    # Fixed endpoints as specified
    endpoints = {
        1: "upperpally pillar no 172",
        2: "sangareddy", 
        3: "KUSHAY GUDA CHARLLA PALLI X ROAD",
        4: "LANGAR HOUSE",
        5: "KUSHAY GUDA BUS DEPOT",
        6: "SAGAR X ROAD",
        7: "ODF(starting)",
        8: "Lakdawala",
        9: "MEHADIPATNAM",
        10: "UPPAL depot",
        11: "GANESH NAGAR (CHINTAL)",
        12: "MALKAJGIRI",
        13: "REHMATH NAGAR",
        14: "DARGA",
        15: "BHEL Metro enclave(Beeramguda)"
    }
    
    # Group students by existing route assignments
    route_groups = {}
    for _, row in df.iterrows():
        route_num = row['route']
        halt = row['halt']
        if pd.notna(route_num) and pd.notna(halt):
            if route_num not in route_groups:
                route_groups[route_num] = []
            route_groups[route_num].append(halt)
    
    routes = []
    
    for route_num in range(1, 16):
        # Get students' stops for this route
        student_stops = route_groups.get(route_num, [])
        unique_stops = list(set(student_stops))
        
        # Get coordinates for stops
        stop_coords = []
        for stop in unique_stops:
            for _, coord_row in coords_df.iterrows():
                if stop.upper() in coord_row['name'].upper() or coord_row['name'].upper() in stop.upper():
                    distance = calculate_distance(bvrith_lat, bvrith_lon, coord_row['latitude'], coord_row['longitude'])
                    stop_coords.append({
                        'name': stop,
                        'lat': coord_row['latitude'],
                        'lon': coord_row['longitude'],
                        'distance': distance
                    })
                    break
        
        # Sort stops by distance from BVRITH for optimal route
        stop_coords.sort(key=lambda x: x['distance'])
        
        # Create optimized route: BVRITH -> sorted stops -> endpoint
        route_stops = ["BVRITH (COLLEGE CAMPUS)"]
        route_stops.extend([stop['name'] for stop in stop_coords])
        route_stops.append(endpoints[route_num])
        
        # Calculate student distribution
        num_students = len(student_stops)
        students_per_stop = num_students // len(unique_stops) if unique_stops else 0
        
        # Create stops data
        stops_data = []
        for i, stop_name in enumerate(route_stops):
            if i == 0:  # BVRITH
                stops_data.append({"stop": stop_name, "students": 0})
            elif i == len(route_stops) - 1:  # Endpoint
                stops_data.append({"stop": stop_name, "students": 0})
            else:  # Student stops
                stops_data.append({"stop": stop_name, "students": students_per_stop})
        
        route = {
            "bus_id": f"Route_{route_num}",
            "route_type": "optimized_existing_assignments",
            "stops": stops_data,
            "students_served": num_students,
            "capacity_utilization": 1.0,
            "bus_capacity": max(num_students, 1),
            "optimization": "geographic_distance_sorted"
        }
        routes.append(route)
    
    optimized_data = {
        "routes": routes,
        "summary": {
            "total_buses_used": 15,
            "total_students_served": sum(len(route_groups.get(i, [])) for i in range(1, 16)),
            "route_type": "optimized_existing_assignments",
            "description": "Geographically optimized routes based on existing student assignments"
        }
    }
    
    with open('optimized_existing_routes.json', 'w') as f:
        json.dump(optimized_data, f, indent=2)
    
    print("✅ Created optimized routes based on existing student assignments:")
    for route in routes:
        stops = route['stops']
        students = route['students_served']
        print(f"{route['bus_id']}: {students} students, {len(stops)} stops")
        print(f"  BVRITH → {stops[-1]['stop']}")
    
    return optimized_data

if __name__ == "__main__":
    create_optimized_existing_routes()
