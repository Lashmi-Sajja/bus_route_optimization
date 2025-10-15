#!/usr/bin/env python3
"""
Verify comprehensive route coverage
"""

import json
import pandas as pd

def verify_comprehensive_coverage():
    """Verify that comprehensive routes cover all stops"""
    
    # Load all available stops
    coords_df = pd.read_csv('locations_with_coords.csv')
    all_stops = set(coords_df['name'])
    
    # Load comprehensive routes
    with open('comprehensive_routes.json', 'r') as f:
        data = json.load(f)
    
    # Get covered stops
    covered_stops = set()
    for route in data['routes']:
        for stop in route['stops']:
            covered_stops.add(stop['stop'])
    
    uncovered = all_stops - covered_stops
    
    print(f"📊 COMPREHENSIVE COVERAGE VERIFICATION")
    print(f"Total Available: {len(all_stops)}")
    print(f"Covered: {len(covered_stops)}")
    print(f"Uncovered: {len(uncovered)}")
    print(f"Coverage: {len(covered_stops)/len(all_stops)*100:.1f}%")
    
    if uncovered:
        print(f"\nUncovered stops: {sorted(uncovered)}")
    else:
        print(f"\n✅ ALL STOPS COVERED!")

if __name__ == "__main__":
    verify_comprehensive_coverage()
