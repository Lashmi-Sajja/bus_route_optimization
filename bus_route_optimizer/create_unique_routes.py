#!/usr/bin/env python3
"""
Create 15 completely unique routes with different endpoints
"""

import json

def create_unique_routes():
    """Create 15 unique routes with different endpoints"""
    
    # Load student data to maintain student count
    with open('bvrith_oneway_system.json', 'r') as f:
        data = json.load(f)
    
    # 15 completely unique route patterns
    unique_routes = {
        1: ["BVRITH (COLLEGE CAMPUS)", "MIYAPUR", "BACHUPALLY", "KONDAPUR"],
        2: ["BVRITH (COLLEGE CAMPUS)", "CHANDANAGAR", "MADINAGUDA", "PATANCHERU"], 
        3: ["BVRITH (COLLEGE CAMPUS)", "BACHUPALLY", "KOMPALLY", "TIRUMALGIRI"],
        4: ["BVRITH (COLLEGE CAMPUS)", "MIYAPUR", "HAFEEZPET", "HYDERNAGAR"],
        5: ["BVRITH (COLLEGE CAMPUS)", "CHANDANAGAR", "BEERAMGUDA", "MUTHANGI"],
        6: ["BVRITH (COLLEGE CAMPUS)", "KOMPALLY", "SUCHITHRA", "DAMMAIGUDA"],
        7: ["BVRITH (COLLEGE CAMPUS)", "MIYAPUR", "NIZAMPET X ROAD", "CALAVARY TEMPLE"],
        8: ["BVRITH (COLLEGE CAMPUS)", "MADINAGUDA", "LINGAMPALLY X ROADS", "ISNAPUR"],
        9: ["BVRITH (COLLEGE CAMPUS)", "BACHUPALLY", "KUSHAY GUDA BUS DEPOT", "NAGARAM"],
        10: ["BVRITH (COLLEGE CAMPUS)", "MIYAPUR", "ALLWYN COLONY X  ROAD", "HAFEEZPET"],
        11: ["BVRITH (COLLEGE CAMPUS)", "CHANDANAGAR", "ASHOK NAGAR", "SANGAREDDY X ROAD"],
        12: ["BVRITH (COLLEGE CAMPUS)", "KOMPALLY", "BOWENPALLY", "AS RAO NAGAR"],
        13: ["BVRITH (COLLEGE CAMPUS)", "MIYAPUR", "BHASHYAM SCHOOL", "MIYAPUR X ROAD"],
        14: ["BVRITH (COLLEGE CAMPUS)", "CHANDANAGAR", "LINGAMPALLY X ROADS", "BEERAMGUDA"],
        15: ["BVRITH (COLLEGE CAMPUS)", "BACHUPALLY", "SUCHITHRA", "BOWENPALLY"]
    }
    
    # Update routes
    for i, route in enumerate(data['routes']):
        route_num = i + 1
        new_stops = unique_routes[route_num]
        
        # Distribute students across stops (excluding BVRITH)
        total_students = route['students_served']
        non_bvrith_stops = len(new_stops) - 1
        base_students = total_students // non_bvrith_stops
        extra_students = total_students % non_bvrith_stops
        
        stops = []
        for j, stop_name in enumerate(new_stops):
            if j == 0:  # BVRITH
                stops.append({"stop": stop_name, "students": 0})
            else:
                students = base_students + (1 if j <= extra_students else 0)
                stops.append({"stop": stop_name, "students": students})
        
        route['stops'] = stops
        route['route_type'] = 'one_way_unique'
    
    # Save unique routes
    with open('unique_oneway_routes.json', 'w') as f:
        json.dump(data, f, indent=2)
    
    print("✅ Created 15 unique routes with different endpoints")
    
    # Verify uniqueness
    endpoints = set()
    duplicates = []
    
    for i, route in enumerate(data['routes']):
        endpoint = route['stops'][-1]['stop']
        route_id = f"Route_{i+1}"
        
        if endpoint in endpoints:
            duplicates.append(f"{route_id} -> {endpoint}")
        else:
            endpoints.add(endpoint)
        
        print(f"  {route_id}: BVRITH → {endpoint} ({route['students_served']} students)")
    
    if duplicates:
        print(f"\n❌ Still have duplicates: {duplicates}")
    else:
        print(f"\n✅ All 15 routes have unique endpoints!")
    
    return len(duplicates) == 0

if __name__ == "__main__":
    create_unique_routes()
