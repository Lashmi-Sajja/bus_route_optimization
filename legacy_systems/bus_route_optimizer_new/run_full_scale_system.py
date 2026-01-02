#!/usr/bin/env python3
"""
Run FULL SCALE bus optimization with ALL 157 coordinates
WARNING: This will take 1+ hours to generate road network matrix
"""

import sys
from pathlib import Path

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from enhanced_main import main

if __name__ == "__main__":
    print("🚀 FULL SCALE Bus Route Optimization System")
    print("⚠️  WARNING: This will process ALL 157 coordinates")
    print("⏱️  Expected time: 1+ hours for road network generation")
    print("🌐 Will make ~25,000 OSRM API calls")
    print()
    
    response = input("Continue with full scale optimization? (y/N): ")
    if response.lower() != 'y':
        print("❌ Cancelled by user")
        sys.exit(0)
    
    print("\n🎯 Starting FULL SCALE optimization...")
    print("   - ALL 157 stops will be processed")
    print("   - Real road network distances (OSRM + geodesic fallback)")
    print("   - 90-minute route constraint")
    print("   - Spatial contiguity validation")
    print("   - MILP exact optimization")
    print("   - Full compliance reporting")
    print()
    
    solution, validation_report = main()
    
    if solution and validation_report:
        print(f"\n🎉 FULL SCALE OPTIMIZATION COMPLETE!")
        print(f"   Stops processed: {len(set(stop['stop'] for route in solution['routes'] for stop in route['stops']))}")
        print(f"   Students served: {solution['summary']['total_students_served']}")
        print(f"   Validation status: {validation_report['validation_status']}")
        
        if validation_report['validation_status'] == 'PASS':
            print("\n🎯 SYSTEM STATUS: FULLY COMPLIANT WITH ALL 157 STOPS")
            sys.exit(0)
        else:
            print("\n⚠️  SYSTEM STATUS: COMPLIANCE ISSUES DETECTED")
            sys.exit(1)
    else:
        print("\n❌ FULL SCALE OPTIMIZATION FAILED")
        sys.exit(2)
