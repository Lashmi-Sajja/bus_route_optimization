#!/usr/bin/env python3
"""
Generate one-way bus routes starting from BVRITH
"""

import json
from final_route_corrector import FinalRouteCorrector

def generate_oneway_system():
    """Generate a complete one-way bus system"""
    
    print("🚌 Generating One-Way Bus Route System")
    print("=" * 50)
    
    # Create route corrector
    corrector = FinalRouteCorrector()
    
    # Generate corrected routes
    corrected_data = corrector.create_corrected_routes()
    
    # Update summary for one-way system
    corrected_data['summary']['route_type'] = 'one_way_from_bvrith'
    corrected_data['summary']['description'] = 'All routes start from BVRITH and end at their respective last stops'
    
    # Save the new system
    with open('bvrith_oneway_system.json', 'w') as f:
        json.dump(corrected_data, f, indent=2)
    
    print(f"✓ Generated {len(corrected_data['routes'])} one-way routes")
    
    # Check what summary keys exist
    summary = corrected_data.get('summary', {})
    if 'total_students_served' in summary:
        print(f"✓ Total students served: {summary['total_students_served']}")
    if 'total_buses_used' in summary:
        print(f"✓ Total buses used: {summary['total_buses_used']}")
    elif 'total_buses' in summary:
        print(f"✓ Total buses used: {summary['total_buses']}")
    
    print("\n📍 Route Summary:")
    print("-" * 50)
    
    for route in corrected_data['routes']:
        stops = route['stops']
        start_stop = stops[0]['stop']
        end_stop = stops[-1]['stop']
        students = route['students_served']
        
        print(f"  {route['bus_id']}: {start_stop} → {end_stop}")
        print(f"    Students: {students}, Stops: {len(stops)}")
        
        # Show all stops
        stop_names = [stop['stop'] for stop in stops]
        print(f"    Route: {' → '.join(stop_names)}")
        print()
    
    return corrected_data

if __name__ == "__main__":
    generate_oneway_system()
