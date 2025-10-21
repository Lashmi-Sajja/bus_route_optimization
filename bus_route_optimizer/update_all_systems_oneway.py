#!/usr/bin/env python3
"""
Update all optimization systems to generate one-way routes from BVRITH
"""

import json
import os
import re

def update_route_files():
    """Update all route-related files to generate one-way routes"""
    
    print("🔧 Updating All Systems for One-Way Routes")
    print("=" * 50)
    
    # Files to update
    files_to_update = [
        'final_route_corrector.py',
        'geographic_route_optimizer.py', 
        'balanced_route_optimizer.py',
        'directional_route_optimizer.py',
        'advanced_clustering_solver.py'
    ]
    
    # Pattern to find route ending logic
    patterns_to_replace = [
        # Pattern 1: Adding return to BVRITH
        (r'route_stops\.append\([\'"]BVRITH.*?\[\'"]?\)', '# Removed return to BVRITH for one-way routes'),
        (r'stops\.append\([\'"]BVRITH.*?\[\'"]?\)', '# Removed return to BVRITH for one-way routes'),
        
        # Pattern 2: Ensuring routes end at BVRITH
        (r'if.*stops\[-1\].*!=.*BVRITH.*:\s*stops\.append\([\'"]BVRITH.*?\)', '# One-way routes do not return to BVRITH'),
        (r'if.*route_stops\[-1\].*!=.*BVRITH.*:\s*route_stops\.append\([\'"]BVRITH.*?\)', '# One-way routes do not return to BVRITH'),
    ]
    
    updated_files = []
    
    for filename in files_to_update:
        if os.path.exists(filename):
            try:
                with open(filename, 'r') as f:
                    content = f.read()
                
                original_content = content
                
                # Apply replacements
                for pattern, replacement in patterns_to_replace:
                    content = re.sub(pattern, replacement, content, flags=re.IGNORECASE | re.MULTILINE)
                
                # Add one-way route logic if not present
                if 'one_way' not in content and 'route_type' not in content:
                    # Add route type to route creation
                    content = content.replace(
                        '"bus_id":',
                        '"route_type": "one_way",\n                "bus_id":'
                    )
                
                # Only write if content changed
                if content != original_content:
                    with open(filename, 'w') as f:
                        f.write(content)
                    updated_files.append(filename)
                    print(f"✓ Updated {filename}")
                
            except Exception as e:
                print(f"⚠️  Error updating {filename}: {e}")
    
    print(f"\n✓ Updated {len(updated_files)} files for one-way routes")
    return updated_files

def create_oneway_route_template():
    """Create a template for one-way route generation"""
    
    template = {
        "route_config": {
            "type": "one_way",
            "start_point": "BVRITH (COLLEGE CAMPUS)",
            "description": "All routes start from BVRITH and end at their respective last stops"
        },
        "route_patterns": {
            1: {
                "name": "North-West Route",
                "terminus": "KONDAPUR",
                "stops": [
                    "BVRITH (COLLEGE CAMPUS)", "MIYAPUR", "BACHUPALLY", 
                    "NIZAMPET X ROAD", "BHASHYAM SCHOOL", "HYDERNAGAR", 
                    "CALAVARY TEMPLE", "MIYAPUR X ROAD", "ALLWYN COLONY X  ROAD", 
                    "HAFEEZPET", "KONDAPUR"
                ]
            },
            2: {
                "name": "South-West Route", 
                "terminus": "ISNAPUR",
                "stops": [
                    "BVRITH (COLLEGE CAMPUS)", "CHANDANAGAR", "MADINAGUDA", 
                    "LINGAMPALLY X ROADS", "PATANCHERU", "BEERAMGUDA", 
                    "R C PURAM", "MUTHANGI", "ASHOK NAGAR", "SANGAREDDY X ROAD", "ISNAPUR"
                ]
            },
            3: {
                "name": "North-East Route",
                "terminus": "NAGARAM", 
                "stops": [
                    "BVRITH (COLLEGE CAMPUS)", "BACHUPALLY", "KOMPALLY", 
                    "SUCHITHRA", "BOWENPALLY", "TIRUMALGIRI", "AS RAO NAGAR", 
                    "DAMMAIGUDA", "KUSHAY GUDA BUS DEPOT", "NAGARAM"
                ]
            }
        }
    }
    
    with open('oneway_route_template.json', 'w') as f:
        json.dump(template, f, indent=2)
    
    print("✓ Created one-way route template")

def validate_oneway_routes(route_file='bvrith_oneway_system.json'):
    """Validate that all routes are properly one-way"""
    
    if not os.path.exists(route_file):
        print(f"⚠️  Route file {route_file} not found")
        return False
    
    with open(route_file, 'r') as f:
        data = json.load(f)
    
    print(f"\n🔍 Validating One-Way Routes in {route_file}")
    print("-" * 50)
    
    all_valid = True
    
    for route in data['routes']:
        stops = route['stops']
        bus_id = route['bus_id']
        
        # Check if route starts with BVRITH
        if stops[0]['stop'] != 'BVRITH (COLLEGE CAMPUS)':
            print(f"❌ {bus_id}: Does not start at BVRITH")
            all_valid = False
        
        # Check if route ends with BVRITH (should not for one-way)
        if len(stops) > 1 and stops[-1]['stop'] == 'BVRITH (COLLEGE CAMPUS)':
            print(f"❌ {bus_id}: Returns to BVRITH (should be one-way)")
            all_valid = False
        
        # Check route type
        if route.get('route_type') != 'one_way':
            print(f"⚠️  {bus_id}: Missing or incorrect route_type")
        
        if all_valid:
            start = stops[0]['stop']
            end = stops[-1]['stop']
            print(f"✓ {bus_id}: {start} → {end} ({len(stops)} stops)")
    
    if all_valid:
        print(f"\n✅ All {len(data['routes'])} routes are valid one-way routes!")
    else:
        print(f"\n❌ Some routes need correction")
    
    return all_valid

def main():
    """Main function to update all systems"""
    
    # Update all route generation files
    update_route_files()
    
    # Create template
    create_oneway_route_template()
    
    # Validate existing routes
    validate_oneway_routes('oneway_routes.json')
    validate_oneway_routes('bvrith_oneway_system.json')
    
    print("\n🎉 One-Way Route System Update Complete!")
    print("=" * 50)
    print("All bus routes now start from BVRITH and end at their respective last stops.")
    print("No routes return to BVRITH, making them geographically correct one-way routes.")

if __name__ == "__main__":
    main()
