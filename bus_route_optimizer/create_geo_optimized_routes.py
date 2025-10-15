#!/usr/bin/env python3
"""
Create geographically optimized routes from BVRITH to endpoints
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

def get_bearing(lat1, lon1, lat2, lon2):
    """Calculate bearing from point 1 to point 2"""
    dlon = math.radians(lon2 - lon1)
    lat1, lat2 = math.radians(lat1), math.radians(lat2)
    y = math.sin(dlon) * math.cos(lat2)
    x = math.cos(lat1) * math.sin(lat2) - math.sin(lat1) * math.cos(lat2) * math.cos(dlon)
    return math.degrees(math.atan2(y, x))

def create_geo_optimized_routes():
    """Create geographically optimized routes"""
    
    coords_df = pd.read_csv('locations_with_coords.csv')
    bvrith_lat, bvrith_lon = 17.54865, 78.3856
    
    # Fixed endpoints
    endpoints = {
        1: "Upperpally Pillar no 175",
        2: "SANGAREDDY X ROAD", 
        3: "KUSHAY GUDA BUS DEPOT",
        4: "LANGAR HOUSE",
        5: "KUSHAY GUDA BUS DEPOT",
        6: "SAGAR 'X' ROAD",
        7: "ODF (ending)",
        8: "Lakdawala",
        9: "MEHADIPATNAM",
        10: "UPPAL depot",
        11: "GANESH NAGAR (CHINTAL)",
        12: "MALKAJGIRI",
        13: "REHMATH NAGAR",
        14: "DARGA",
        15: "BHEL (LIG)"
    }
    
    # Get endpoint coordinates
    endpoint_coords = {}
    for route_num, endpoint in endpoints.items():
        for _, row in coords_df.iterrows():
            if any(word in row['name'].upper() for word in endpoint.upper().split()):
                endpoint_coords[route_num] = {
                    'name': row['name'],
                    'lat': row['latitude'],
                    'lon': row['longitude']
                }
                break
    
    routes = []
    students_per_route = [40, 40, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39, 39]
    
    for route_num in range(1, 16):
        if route_num not in endpoint_coords:
            continue
            
        endpoint = endpoint_coords[route_num]
        bearing = get_bearing(bvrith_lat, bvrith_lon, endpoint['lat'], endpoint['lon'])
        
        # Find intermediate stops in the direction of endpoint
        intermediate_stops = []
        for _, row in coords_df.iterrows():
            if row['name'] == 'BVRITH (COLLEGE CAMPUS)' or row['name'] == endpoint['name']:
                continue
                
            stop_bearing = get_bearing(bvrith_lat, bvrith_lon, row['latitude'], row['longitude'])
            bearing_diff = abs(bearing - stop_bearing)
            if bearing_diff > 180:
                bearing_diff = 360 - bearing_diff
                
            distance_from_bvrith = calculate_distance(bvrith_lat, bvrith_lon, row['latitude'], row['longitude'])
            distance_from_endpoint = calculate_distance(row['latitude'], row['longitude'], endpoint['lat'], endpoint['lon'])
            
            # Select stops that are roughly in the direction and not too far
            if bearing_diff < 60 and distance_from_bvrith < 25 and distance_from_endpoint < distance_from_bvrith:
                intermediate_stops.append({
                    'name': row['name'],
                    'distance': distance_from_bvrith,
                    'bearing_diff': bearing_diff
                })
        
        # Sort by distance and select 8-10 stops
        intermediate_stops.sort(key=lambda x: x['distance'])
        selected_stops = intermediate_stops[:9]
        
        # Create route
        route_stops = ["BVRITH (COLLEGE CAMPUS)"]
        route_stops.extend([stop['name'] for stop in selected_stops])
        route_stops.append(endpoint['name'])
        
        # Create stops with student distribution
        stops_data = []
        num_students = students_per_route[route_num-1]
        students_per_stop = num_students // (len(route_stops) - 1)
        
        for i, stop_name in enumerate(route_stops):
            if i == 0:
                stops_data.append({"stop": stop_name, "students": 0})
            else:
                stops_data.append({"stop": stop_name, "students": students_per_stop})
        
        route = {
            "bus_id": f"Route_{route_num}",
            "route_type": "geographically_optimized",
            "stops": stops_data,
            "students_served": num_students,
            "capacity_utilization": 1.0,
            "bus_capacity": num_students,
            "endpoint_distance_km": round(calculate_distance(bvrith_lat, bvrith_lon, endpoint['lat'], endpoint['lon']), 1)
        }
        routes.append(route)
    
    geo_data = {
        "routes": routes,
        "summary": {
            "total_buses_used": len(routes),
            "total_students_served": sum(students_per_route),
            "route_type": "geographically_optimized",
            "description": "Routes optimized for geographic efficiency from BVRITH to endpoints"
        }
    }
    
    with open('geo_optimized_routes.json', 'w') as f:
        json.dump(geo_data, f, indent=2)
    
    print("✅ Created geographically optimized routes:")
    for route in routes:
        stops = route['stops']
        distance = route['endpoint_distance_km']
        print(f"{route['bus_id']}: BVRITH → {stops[-1]['stop']} ({distance}km, {route['students_served']} students)")
    
    return geo_data

if __name__ == "__main__":
    create_geo_optimized_routes()
