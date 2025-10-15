#!/usr/bin/env python3
"""
Check if all 156 stops are covered in the current solution
"""

import json
import pandas as pd

def check_stop_coverage():
    """Check how many stops are covered vs total available"""
    
    # Load all available stops
    coords_df = pd.read_csv('locations_with_coords.csv')
    all_stops = set(coords_df['name'])
    total_available_stops = len(all_stops)
    
    # Load current routes
    with open('final_corrected_routes.json', 'r') as f:
        data = json.load(f)
    
    # Get stops covered in current solution
    covered_stops = set()
    for route in data['routes']:
        for stop in route['stops']:
            covered_stops.add(stop['stop'])
    
    uncovered_stops = all_stops - covered_stops
    
    print(f"📊 STOP COVERAGE ANALYSIS")
    print(f"Total Available Stops: {total_available_stops}")
    print(f"Covered Stops: {len(covered_stops)}")
    print(f"Uncovered Stops: {len(uncovered_stops)}")
    print(f"Coverage Percentage: {len(covered_stops)/total_available_stops*100:.1f}%")
    
    if uncovered_stops:
        print(f"\n❌ UNCOVERED STOPS ({len(uncovered_stops)}):")
        for stop in sorted(uncovered_stops):
            print(f"  - {stop}")
    else:
        print(f"\n✅ ALL STOPS COVERED!")
    
    return len(covered_stops), total_available_stops

if __name__ == "__main__":
    check_stop_coverage()
