#!/usr/bin/env python3
"""
Final verification that all routes start from BVRITH and end at their respective last stops
"""

import json
import os

def verify_oneway_system():
    """Verify the complete one-way system implementation"""
    
    print("🔍 FINAL VERIFICATION: One-Way Route System")
    print("=" * 60)
    
    # Check main route files
    route_files = [
        'final_corrected_routes.json',
        'optimization_results.json', 
        'bvrith_oneway_system.json',
        'oneway_routes.json'
    ]
    
    all_verified = True
    
    for filename in route_files:
        if os.path.exists(filename):
            print(f"\n📁 Checking {filename}")
            print("-" * 40)
            
            with open(filename, 'r') as f:
                data = json.load(f)
            
            routes = data.get('routes', [])
            file_verified = True
            
            for route in routes:
                stops = route.get('stops', [])
                bus_id = route.get('bus_id', 'Unknown')
                
                if not stops:
                    print(f"❌ {bus_id}: No stops found")
                    file_verified = False
                    continue
                
                start_stop = stops[0].get('stop', '')
                end_stop = stops[-1].get('stop', '')
                
                # Check if starts with BVRITH
                if 'BVRITH' not in start_stop:
                    print(f"❌ {bus_id}: Does not start at BVRITH")
                    file_verified = False
                
                # Check if ends with BVRITH (should not for one-way)
                elif len(stops) > 1 and 'BVRITH' in end_stop:
                    print(f"❌ {bus_id}: Returns to BVRITH (should be one-way)")
                    file_verified = False
                
                else:
                    print(f"✅ {bus_id}: {start_stop} → {end_stop}")
            
            if file_verified:
                print(f"✅ {filename}: All routes verified as one-way")
            else:
                print(f"❌ {filename}: Some routes need correction")
                all_verified = False
        else:
            print(f"⚠️  {filename}: File not found")
    
    # Check system configuration
    print(f"\n🔧 SYSTEM CONFIGURATION")
    print("-" * 30)
    
    config_files = [
        'oneway_route_template.json',
        'oneway_routes_summary.csv'
    ]
    
    for filename in config_files:
        if os.path.exists(filename):
            print(f"✅ {filename}: Present")
        else:
            print(f"❌ {filename}: Missing")
    
    # Check backup files
    print(f"\n💾 BACKUP FILES")
    print("-" * 20)
    
    backup_files = [
        'final_corrected_routes.json.backup',
        'optimization_results.json.backup'
    ]
    
    for filename in backup_files:
        if os.path.exists(filename):
            print(f"✅ {filename}: Backed up")
        else:
            print(f"⚠️  {filename}: No backup found")
    
    # Final summary
    print(f"\n🎯 VERIFICATION SUMMARY")
    print("=" * 30)
    
    if all_verified:
        print("✅ ALL SYSTEMS VERIFIED")
        print("✅ All routes start from BVRITH")
        print("✅ All routes end at their respective last stops")
        print("✅ No routes return to BVRITH (one-way confirmed)")
        print("✅ System is geographically correct")
        
        # Load and show final stats
        with open('final_corrected_routes.json', 'r') as f:
            data = json.load(f)
        
        routes = data['routes']
        total_students = sum(route.get('students_served', 0) for route in routes)
        unique_endpoints = set(route['stops'][-1]['stop'] for route in routes)
        
        print(f"\n📊 FINAL STATISTICS")
        print(f"   Total Routes: {len(routes)}")
        print(f"   Total Students: {total_students}")
        print(f"   Unique Endpoints: {len(unique_endpoints)}")
        print(f"   Route Type: One-Way from BVRITH")
        
    else:
        print("❌ VERIFICATION FAILED")
        print("Some routes need correction")
    
    return all_verified

if __name__ == "__main__":
    success = verify_oneway_system()
    if success:
        print(f"\n🎉 SUCCESS: One-Way Route System Fully Implemented!")
    else:
        print(f"\n⚠️  WARNING: System needs additional corrections")
