#!/usr/bin/env python3
"""
Run GEOGRAPHIC bus optimization system
Terminus-based sectors with no stop overlap
"""

import sys
from pathlib import Path
import json

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from optimized_data_loader import load_travel_matrix_data
from geographic_route_optimizer import GeographicRouteOptimizer
from constraint_validator_enhanced import EnhancedConstraintValidator
from output_formatter_enhanced import EnhancedOutputFormatter

def main():
    print("🚀 GEOGRAPHIC Bus Route Optimization")
    print("🗺️  Terminus-Based Sectors + No Stop Overlap")
    print("⏱️  One-Way Routes: Depot → Stops → Terminus")
    print()
    print("✅ GEOGRAPHIC FEATURES:")
    print("   - 15 terminus-guided sectors")
    print("   - Each stop assigned to exactly ONE route")
    print("   - No overlapping stops between routes")
    print("   - One-way routing (depot to terminus)")
    print("   - Geographic sector assignment")
    print("   - Real bus capacities used")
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
        
        # Initialize geographic optimizer
        print("\n🔧 Initializing Geographic Route Optimizer...")
        optimizer = GeographicRouteOptimizer(data)
        
        # Solve with geographic approach
        solution = optimizer.solve()
        
        if not solution:
            print("❌ No solution found!")
            return
        
        # Validation
        print("\n🔍 Running constraint validation...")
        validator = EnhancedConstraintValidator()
        is_valid, errors = validator.validate_solution(solution, coordinates)
        
        validation_report = validator.save_validation_report(
            solution, coordinates, 'geographic_validation_report.json'
        )
        
        # Output formatting
        print("\n📤 Generating outputs...")
        formatter = EnhancedOutputFormatter()
        outputs = formatter.export_all_formats(solution, coordinates, validation_report)
        
        # Display results
        print("\n✅ Geographic Route Optimization Complete!")
        print("=" * 60)
        
        summary = solution['summary']
        print(f"📈 GEOGRAPHIC PERFORMANCE:")
        print(f"   Students served: {summary['total_students_served']}/588")
        print(f"   Buses used: {summary['total_buses_used']}/15")
        print(f"   Total time: {summary['total_time_minutes']:.1f} minutes")
        print(f"   Avg capacity: {summary['average_capacity_utilization']:.1%}")
        
        print(f"\n🔍 CONSTRAINT COMPLIANCE:")
        print(f"   Overall: {validation_report['validation_status']}")
        print(f"   90-min compliance: {summary['routes_within_90min']}/{len(solution['routes'])} routes")
        print(f"   Routes exceeding 90min: {summary['routes_exceeding_90min']}")
        print(f"   Constraint satisfied: {'✅ YES' if summary['constraint_compliance'] else '❌ NO'}")
        
        print(f"\n🚌 GEOGRAPHIC ROUTE DETAILS:")
        for route in solution['routes']:
            time_status = "✅" if not route['exceeds_90_min'] else "❌"
            capacity_status = "✅" if route['capacity_utilization'] <= 1.0 else "❌"
            
            print(f"   {route['bus_id']}: {route['students_served']}/{route['bus_capacity']} students, "
                  f"{route['total_time_minutes']:.1f}min {time_status}, "
                  f"{route['capacity_utilization']:.1%} capacity {capacity_status}")
            print(f"      → Terminus: {route['terminus']}")
        
        # Save results
        output_path = Path("geographic_results.json")
        with open(output_path, 'w') as f:
            json.dump(solution, f, indent=2)
        
        print(f"\n💾 FILES GENERATED:")
        print(f"   📄 final_routes.csv - Geographic route details")
        print(f"   🗺️  routes.geojson - Route visualization")
        print(f"   📊 compliance_report.json - Compliance analysis")
        print(f"   🔍 geographic_validation_report.json - Validation details")
        print(f"   💾 {output_path} - Complete solution")
        
        # Detailed violations
        print(f"\n📋 DETAILED VIOLATION REPORT:")
        if errors:
            for i, error in enumerate(errors, 1):
                print(f"   {i}. {error}")
        else:
            print("   ✅ No violations detected")
        
        # Check for stop overlap
        all_stops_used = []
        for route in solution['routes']:
            for stop_info in route['stops']:
                if stop_info['stop'] != data['stops'][data['depot']]:  # Exclude depot
                    all_stops_used.append(stop_info['stop'])
        
        unique_stops = set(all_stops_used)
        print(f"\n📍 STOP OVERLAP CHECK:")
        print(f"   Total stop assignments: {len(all_stops_used)}")
        print(f"   Unique stops used: {len(unique_stops)}")
        if len(all_stops_used) == len(unique_stops):
            print("   ✅ No stop overlap detected")
        else:
            print(f"   ❌ {len(all_stops_used) - len(unique_stops)} overlapping assignments")
        
        # Final status
        if (summary['constraint_compliance'] and 
            len(all_stops_used) == len(unique_stops)):
            print(f"\n🎉 SUCCESS: Geographic routing with no overlap!")
        else:
            print(f"\n⚠️  Issues detected - check details above")
            
    except Exception as e:
        print(f"❌ Error in geographic optimization: {e}")
        import traceback
        traceback.print_exc()

# Configure for one-way routes
ROUTE_TYPE = "one_way"
START_POINT = "BVRITH (COLLEGE CAMPUS)"

if __name__ == "__main__":
    main()
