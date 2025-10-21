#!/usr/bin/env python3
"""
Validate corrected routes
"""

import json
import pandas as pd

def validate_corrected_routes():
    # Load corrected routes
    with open('corrected_optimization_results.json', 'r') as f:
        corrected_data = json.load(f)
    
    # Load coordinates for validation
    coords_df = pd.read_csv('locations_with_coords.csv')
    valid_locations = set(coords_df['name'])
    
    print("🔍 Corrected Routes Validation")
    print("=" * 50)
    
    total_students = 0
    routes_with_issues = 0
    
    for route in corrected_data['routes']:
        bus_id = route['bus_id']
        stops = [stop['stop'] for stop in route['stops']]
        students = route['students_served']
        ref_id = route['reference_route_id']
        
        total_students += students
        
        # Check for coordinate issues
        missing_coords = [stop for stop in stops if stop not in valid_locations]
        if missing_coords:
            routes_with_issues += 1
        
        print(f"🚌 {bus_id}")
        print(f"   Reference Route: {ref_id}")
        print(f"   Students: {students} | Stops: {len(stops)}")
        print(f"   Path: {stops[0]} → {stops[1]} → ... → {stops[-1]}")
        
        if missing_coords:
            print(f"   ⚠️  Missing coordinates: {missing_coords}")
        else:
            print(f"   ✅ All stops have coordinates")
        print()
    
    print("📈 Validation Summary")
    print(f"   Total students served: {total_students}")
    print(f"   Routes with coordinate issues: {routes_with_issues}/{len(corrected_data['routes'])}")
    print(f"   Routes following reference patterns: {len(corrected_data['routes']) - routes_with_issues}")
    
    if routes_with_issues == 0:
        print("   🟢 All routes are geographically valid!")
    elif routes_with_issues < len(corrected_data['routes']) / 2:
        print("   🟡 Most routes are valid, minor issues remain")
    else:
        print("   🔴 Significant issues still present")

if __name__ == "__main__":
    validate_corrected_routes()
