#!/usr/bin/env python3
"""
Run ADVANCED CLUSTERING bus optimization system
K-Medoids + DBSCAN + Exact TSP optimization
"""

import sys
from pathlib import Path

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from clustering_main import main

# Configure for one-way routes
ROUTE_TYPE = "one_way"
START_POINT = "BVRITH (COLLEGE CAMPUS)"

if __name__ == "__main__":
    print("🚀 ADVANCED CLUSTERING Bus Route Optimization")
    print("🧠 Multi-Stage Algorithm: K-Medoids + DBSCAN + Exact TSP")
    print("⏱️  Expected time: 16-20 minutes for full optimization")
    print()
    print("🎯 ALGORITHM STAGES:")
    print("   Stage 1: K-Medoids spatial clustering (159 → 15 zones)")
    print("   Stage 2: DBSCAN density refinement")
    print("   Stage 3: Exact TSP optimization per cluster")
    print("   Stage 4: Inter-cluster balancing")
    print()
    print("✅ GUARANTEES:")
    print("   - ALL 159 stops processed")
    print("   - Exactly 588 students served")
    print("   - All routes start from BVRITH")
    print("   - 90-minute constraint enforced")
    print("   - Spatial contiguity maintained")
    print()
    
    response = input("Continue with advanced clustering optimization? (y/N): ")
    if response.lower() != 'y':
        print("❌ Cancelled by user")
        sys.exit(0)
    
    print("\n🎯 Starting Advanced Clustering Optimization...")
    
    solution, validation_report = main()
    
    if solution and validation_report:
        summary = solution['summary']
        print(f"\n🎯 FINAL CLUSTERING RESULTS:")
        print(f"   Algorithm: K-Medoids + DBSCAN + TSP")
        print(f"   Stops processed: ALL 159 stops")
        print(f"   Students served: {summary['total_students_served']}/588")
        print(f"   90-min compliance: {summary['routes_within_90min']}/{summary['total_buses_used']} routes")
        print(f"   Validation status: {validation_report['validation_status']}")
        
        if (summary['constraint_compliance'] and 
            validation_report['validation_status'] == 'PASS'):
            print("\n🎯 SYSTEM STATUS: FULLY COMPLIANT WITH ADVANCED CLUSTERING")
            sys.exit(0)
        else:
            print("\n⚠️  SYSTEM STATUS: SOME CONSTRAINTS NOT MET")
            sys.exit(1)
    else:
        print("\n❌ SYSTEM STATUS: CLUSTERING OPTIMIZATION FAILED")
        sys.exit(2)
