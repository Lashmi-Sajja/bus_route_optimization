#!/usr/bin/env python3
"""
Run BALANCED bus optimization system
Even time coverage + All 588 students served
"""

import sys
from pathlib import Path
import json

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from optimized_data_loader import load_travel_matrix_data
from balanced_route_optimizer import BalancedRouteOptimizer
from constraint_validator_enhanced import EnhancedConstraintValidator
from output_formatter_enhanced import EnhancedOutputFormatter

def main():
    print("🚀 BALANCED Bus Route Optimization")
    print("⚖️  Even Time Coverage + All Students Served")
    print("⏱️  Target: ~75 minutes per route")
    print()
    print("✅ BALANCED FEATURES:")
    print("   - Even time distribution across all 15 buses")
    print("   - Exactly 588 students served")
    print("   - ~39 students per route (balanced load)")
    print("   - All routes ≤90 minutes")
    print("   - Round-robin stop distribution")
    print()
    
    try:
        # Load data
        print("📊 Loading travel matrix data...")
        data = load_travel_matrix_data()
        
        # Load coordinates
        try:
            import pandas as pd
            coords_df = pd.read_csv('data/locations_with_coords.csv')
            coordinates = coords_df.to_dict('records')
        except:
            coordinates = []
        
        # Initialize balanced optimizer
        print("\n🔧 Initializing Balanced Route Optimizer...")
        optimizer = BalancedRouteOptimizer(data)
        
        # Solve with balanced approach
        solution = optimizer.solve()
        
        if not solution:
            print("❌ No solution found!")
            return
        
        # Validation
        print("\n🔍 Running constraint validation...")
        validator = EnhancedConstraintValidator()
        is_valid, errors = validator.validate_solution(solution, coordinates)
        
        validation_report = validator.save_validation_report(
            solution, coordinates, 'balanced_validation_report.json'
        )
        
        # Output formatting
        print("\n📤 Generating outputs...")
        formatter = EnhancedOutputFormatter()
        outputs = formatter.export_all_formats(solution, coordinates, validation_report)
        
        # Display results
        print("\n✅ Balanced Route Optimization Complete!")
        print("=" * 60)
        
        summary = solution['summary']
        print(f"📈 BALANCED PERFORMANCE:")
        print(f"   Students served: {summary['total_students_served']}/588")
        print(f"   Buses used: {summary['total_buses_used']}/15")
        print(f"   Average route time: {summary['average_route_time']:.1f} minutes")
        print(f"   Total time: {summary['total_time_minutes']:.1f} minutes")
        print(f"   Avg capacity: {summary['average_capacity_utilization']:.1%}")
        
        print(f"\n🔍 CONSTRAINT COMPLIANCE:")
        print(f"   Overall: {validation_report['validation_status']}")
        print(f"   90-min compliance: {summary['routes_within_90min']}/{len(solution['routes'])} routes")
        print(f"   Routes exceeding 90min: {summary['routes_exceeding_90min']}")
        print(f"   Constraint satisfied: {'✅ YES' if summary['constraint_compliance'] else '❌ NO'}")
        
        print(f"\n🚌 BALANCED ROUTE DETAILS:")
        for route in solution['routes']:
            time_status = "✅" if not route['exceeds_90_min'] else "❌"
            capacity_status = "✅" if route['capacity_utilization'] <= 1.0 else "❌"
            
            print(f"   {route['bus_id']}: {route['students_served']} students, "
                  f"{route['total_time_minutes']:.1f}min {time_status}, "
                  f"{route['capacity_utilization']:.1%} capacity {capacity_status}")
        
        # Save results
        output_path = Path("balanced_results.json")
        with open(output_path, 'w') as f:
            json.dump(solution, f, indent=2)
        
        print(f"\n💾 FILES GENERATED:")
        print(f"   📄 final_routes.csv - Balanced route details")
        print(f"   🗺️  routes.geojson - Route visualization")
        print(f"   📊 compliance_report.json - Compliance analysis")
        print(f"   🔍 balanced_validation_report.json - Validation details")
        print(f"   💾 {output_path} - Complete solution")
        
        # Detailed violations
        print(f"\n📋 DETAILED VIOLATION REPORT:")
        if errors:
            for i, error in enumerate(errors, 1):
                print(f"   {i}. {error}")
        else:
            print("   ✅ No violations detected")
        
        # Final status
        if summary['constraint_compliance'] and summary['total_students_served'] == 588:
            print(f"\n🎉 SUCCESS: Balanced solution achieved!")
            print(f"   ✅ All 588 students served")
            print(f"   ✅ Even time distribution")
            print(f"   ✅ All routes ≤90 minutes")
        else:
            print(f"\n⚠️  Issues detected:")
            if summary['total_students_served'] != 588:
                print(f"   ❌ Students: {summary['total_students_served']}/588")
            if not summary['constraint_compliance']:
                print(f"   ❌ Time violations: {summary['routes_exceeding_90min']} routes")
            
    except Exception as e:
        print(f"❌ Error in balanced optimization: {e}")
        import traceback
        traceback.print_exc()

# Configure for one-way routes
ROUTE_TYPE = "one_way"
START_POINT = "BVRITH (COLLEGE CAMPUS)"

if __name__ == "__main__":
    main()
