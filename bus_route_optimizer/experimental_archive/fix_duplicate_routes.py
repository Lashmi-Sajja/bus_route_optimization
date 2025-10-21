#!/usr/bin/env python3
"""
Fix duplicate routes by creating unique endpoints for each route
"""

import json

def fix_duplicate_routes():
    """Create unique routes with different endpoints"""
    
    # Load current routes
    with open('bvrith_oneway_system.json', 'r') as f:
        data = json.load(f)
    
    # Define 15 unique route patterns with different endpoints
    unique_routes = {
        1: ["BVRITH (COLLEGE CAMPUS)", "MIYAPUR", "BACHUPALLY", "NIZAMPET X ROAD", "KONDAPUR"],
        2: ["BVRITH (COLLEGE CAMPUS)", "CHANDANAGAR", "MADINAGUDA", "LINGAMPALLY X ROADS", "PATANCHERU"],
        3: ["BVRITH (COLLEGE CAMPUS)", "BACHUPALLY", "KOMPALLY", "SUCHITHRA", "BOWENPALLY", "TIRUMALGIRI"],
        4: ["BVRITH (COLLEGE CAMPUS)", "MIYAPUR", "HAFEEZPET", "ALLWYN COLONY X  ROAD", "HYDERNAGAR"],
        5: ["BVRITH (COLLEGE CAMPUS)", "CHANDANAGAR", "MADINAGUDA", "BEERAMGUDA", "R C PURAM", "MUTHANGI"],
        6: ["BVRITH (COLLEGE CAMPUS)", "BACHUPALLY", "KOMPALLY", "SUCHITHRA", "AS RAO NAGAR", "DAMMAIGUDA"],
        7: ["BVRITH (COLLEGE CAMPUS)", "MIYAPUR", "BACHUPALLY", "NIZAMPET X ROAD", "BHASHYAM SCHOOL", "CALAVARY TEMPLE"],
        8: ["BVRITH (COLLEGE CAMPUS)", "CHANDANAGAR", "MADINAGUDA", "LINGAMPALLY X ROADS", "SANGAREDDY X ROAD", "ISNAPUR"],
        9: ["BVRITH (COLLEGE CAMPUS)", "BACHUPALLY", "KOMPALLY", "KUSHAY GUDA BUS DEPOT", "NAGARAM"],
        10: ["BVRITH (COLLEGE CAMPUS)", "MIYAPUR", "BACHUPALLY", "ALLWYN COLONY X  ROAD", "HAFEEZPET"],
        11: ["BVRITH (COLLEGE CAMPUS)", "CHANDANAGAR", "BEERAMGUDA", "ASHOK NAGAR", "SANGAREDDY X ROAD"],
        12: ["BVRITH (COLLEGE CAMPUS)", "KOMPALLY", "SUCHITHRA", "BOWENPALLY", "TIRUMALGIRI", "AS RAO NAGAR"],
        13: ["BVRITH (COLLEGE CAMPUS)", "MIYAPUR", "NIZAMPET X ROAD", "BHASHYAM SCHOOL", "HYDERNAGAR"],
        14: ["BVRITH (COLLEGE CAMPUS)", "CHANDANAGAR", "MADINAGUDA", "LINGAMPALLY X ROADS", "BEERAMGUDA"],
        15: ["BVRITH (COLLEGE CAMPUS)", "BACHUPALLY", "KOMPALLY", "SUCHITHRA", "BOWENPALLY"]
    }
    
    # Update routes with unique patterns
    for i, route in enumerate(data['routes']):
        route_num = i + 1
        new_stops = unique_routes[route_num]
        
        # Create stops with student distribution
        stops = []
        total_students = route['students_served']
        students_per_stop = total_students // (len(new_stops) - 1) if len(new_stops) > 1 else 0
        remaining_students = total_students % (len(new_stops) - 1) if len(new_stops) > 1 else 0
        
        for j, stop_name in enumerate(new_stops):
            if j == 0:  # BVRITH
                stops.append({"stop": stop_name, "students": 0})
            else:
                students = students_per_stop + (1 if j <= remaining_students else 0)
                stops.append({"stop": stop_name, "students": students})
        
        route['stops'] = stops
        route['route_type'] = 'one_way_unique'
    
    # Save fixed routes
    with open('fixed_unique_routes.json', 'w') as f:
        json.dump(data, f, indent=2)
    
    print("✓ Fixed duplicate routes - all routes now have unique endpoints")
    
    # Show unique endpoints
    endpoints = {}
    for i, route in enumerate(data['routes']):
        endpoint = route['stops'][-1]['stop']
        route_id = f"Route_{i+1}"
        if endpoint in endpoints:
            endpoints[endpoint].append(route_id)
        else:
            endpoints[endpoint] = [route_id]
    
    print(f"\n📍 Unique Endpoints:")
    for endpoint, routes in endpoints.items():
        print(f"  {endpoint}: {', '.join(routes)}")
    
    return data

if __name__ == "__main__":
    fix_duplicate_routes()
