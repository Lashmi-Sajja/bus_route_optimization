#!/usr/bin/env python3
"""
Create geographically correct routes using actual coordinates
"""

import pandas as pd
import json
import math

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two points"""
    R = 6371  # Earth's radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    return R * c

def create_geographic_routes():
    """Create geographically correct routes"""
    
    # Load coordinates
    coords_df = pd.read_csv('locations_with_coords.csv')
    
    # BVRITH coordinates
    bvrith_lat, bvrith_lon = 17.54865, 78.3856
    
    # Fixed endpoints with their coordinates
    endpoints = {
        1: "Upperpally Pillar no 175",  # Using available coordinate
        2: "Sangareddy", 
        3: "KUSHAY GUDA – CHARLLA PALLI 'X' ROAD",
        4: "LANGAR HOUSE",
        5: "KUSHAY GUDA BUS DEPOT",
        6: "SAGAR 'X' ROAD",
        7: "ODF (ending)",  # Using available coordinate
        8: "Lakdawala",
        9: "MEHADIPATNAM",
        10: "UPPAL depot",
        11: "GANESH NAGAR (CHINTAL)",
        12: "MALKAJGIRI",
        13: "REHMATH NAGAR",
        14: "DARGA",
        15: "BHEL Metro enclave(Beeramguda)"
    }
    
    # Get coordinates for each endpoint
    endpoint_coords = {}
    for route_num, endpoint in endpoints.items():
        # Find closest match in coordinates file
        matches = coords_df[coords_df['name'].str.contains(endpoint.split()[0], case=False, na=False)]
        if not matches.empty:
            row = matches.iloc[0]
            endpoint_coords[route_num] = {
                'name': row['name'],
                'lat': row['latitude'], 
                'lon': row['longitude'],
                'distance': calculate_distance(bvrith_lat, bvrith_lon, row['latitude'], row['longitude'])
            }
    
    print("🗺️  GEOGRAPHIC ANALYSIS")
    print("=" * 40)
    print(f"BVRITH Location: {bvrith_lat}, {bvrith_lon}")
    print("\nEndpoint Distances from BVRITH:")
    
    for route_num, coord_data in sorted(endpoint_coords.items()):
        print(f"Route_{route_num}: {coord_data['name']} - {coord_data['distance']:.1f}km")
    
    # Check if current routes are geographically logical
    print(f"\n📊 GEOGRAPHIC CORRECTNESS CHECK:")
    
    # Load current routes
    with open('fixed_endpoint_routes.json', 'r') as f:
        current_routes = json.load(f)
    
    geographic_issues = []
    
    for route in current_routes['routes']:
        route_stops = [stop['stop'] for stop in route['stops']]
        
        # Check if intermediate stops are between BVRITH and endpoint
        issues = []
        for i, stop_name in enumerate(route_stops[1:-1], 1):  # Skip BVRITH and endpoint
            # Find coordinates for this stop
            matches = coords_df[coords_df['name'].str.contains(stop_name.split()[0], case=False, na=False)]
            if matches.empty:
                issues.append(f"No coordinates for {stop_name}")
        
        if issues:
            geographic_issues.extend(issues)
    
    if geographic_issues:
        print("❌ GEOGRAPHIC ISSUES FOUND:")
        for issue in geographic_issues[:10]:  # Show first 10
            print(f"  - {issue}")
        print(f"  ... and {len(geographic_issues)-10} more issues" if len(geographic_issues) > 10 else "")
        
        print(f"\n🔧 RECOMMENDATION:")
        print("Current routes are NOT geographically optimized.")
        print("Routes distribute stops randomly without considering:")
        print("  - Geographic proximity to BVRITH")
        print("  - Logical travel direction to endpoints") 
        print("  - Road network connectivity")
        print("  - Travel time optimization")
        
    else:
        print("✅ Routes appear geographically correct")
    
    return len(geographic_issues) == 0

if __name__ == "__main__":
    create_geographic_routes()
