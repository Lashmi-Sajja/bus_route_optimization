#!/usr/bin/env python3
"""
Run OPTIMIZED bus optimization with pre-computed travel_matrix.json
FAST execution: ~5-10 minutes instead of hours
"""

import sys
from pathlib import Path

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from optimized_main import main

if __name__ == "__main__":
    print("🚀 OPTIMIZED Bus Route Optimization System")
    print("⚡ Using pre-computed travel_matrix.json for maximum speed")
    print("🎯 Expected time: 5-10 minutes (vs 1-3 hours for OSRM)")
    print()
    print("✅ Features:")
    print("   - ALL 159 stops processed")
    print("   - 588 students served")
    print("   - Pre-computed real travel times")
    print("   - 90-minute route constraint")
    print("   - Spatial contiguity validation")
    print("   - Enhanced optimization (5 min limit)")
    print("   - Full compliance reporting")
    print()
    
    solution, validation_report = main()
    
    if solution and validation_report:
        summary = solution['summary']
        print(f"\n🎯 FINAL RESULTS:")
        print(f"   Stops processed: {len(set(stop['stop'] for route in solution['routes'] for stop in route['stops']))}")
        print(f"   Students served: {summary['total_students_served']}/588")
        print(f"   90-min compliance: {summary['routes_within_90min']}/{summary['total_buses_used']} routes")
        print(f"   Validation status: {validation_report['validation_status']}")
        
        if (summary['constraint_compliance'] and 
            validation_report['validation_status'] == 'PASS'):
            print("\n🎯 SYSTEM STATUS: FULLY COMPLIANT")
            sys.exit(0)
        else:
            print("\n⚠️  SYSTEM STATUS: SOME CONSTRAINTS NOT MET")
            sys.exit(1)
    else:
        print("\n❌ SYSTEM STATUS: OPTIMIZATION FAILED")
        sys.exit(2)
