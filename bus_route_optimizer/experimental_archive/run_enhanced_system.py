#!/usr/bin/env python3
"""
Run enhanced bus optimization system with full compliance
"""

import sys
from pathlib import Path

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from enhanced_main import main

# Configure for one-way routes
ROUTE_TYPE = "one_way"
START_POINT = "BVRITH (COLLEGE CAMPUS)"

if __name__ == "__main__":
    print("🚀 Starting Enhanced Bus Route Optimization System")
    print("   - Road network distance calculation")
    print("   - 90-minute route constraint")
    print("   - Spatial contiguity validation")
    print("   - MILP exact optimization")
    print("   - Full compliance reporting")
    print()
    
    solution, validation_report = main()
    
    if solution and validation_report:
        if validation_report['validation_status'] == 'PASS':
            print("\n🎯 SYSTEM STATUS: FULLY COMPLIANT")
            sys.exit(0)
        else:
            print("\n⚠️  SYSTEM STATUS: COMPLIANCE ISSUES DETECTED")
            sys.exit(1)
    else:
        print("\n❌ SYSTEM STATUS: OPTIMIZATION FAILED")
        sys.exit(2)
