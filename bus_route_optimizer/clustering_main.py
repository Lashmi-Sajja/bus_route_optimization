"""Main execution script for advanced clustering approach"""
import json
import pandas as pd
from pathlib import Path
from optimized_data_loader import load_travel_matrix_data
from advanced_clustering_solver import AdvancedClusteringSolver
from constraint_validator_enhanced import EnhancedConstraintValidator
from output_formatter_enhanced import EnhancedOutputFormatter

def main():
    """Advanced clustering-based optimization"""
    print("🚌 Advanced Clustering Bus Route Optimization")
    print("=" * 60)
    print("🎯 K-Medoids + DBSCAN + Exact TSP Optimization")
    print("📊 ALL 159 stops, 588 students, 90-minute constraint")
    print("=" * 60)
    
    try:
        # 1. Load data
        print("\n📊 Loading travel matrix data...")
        data = load_travel_matrix_data()
        
        # Load coordinates for validation
        try:
            coords_df = pd.read_csv('data/locations_with_coords.csv')
            coordinates = coords_df.to_dict('records')
        except:
            coordinates = []
            print("   Warning: Could not load coordinates for validation")
        
        # 2. Initialize advanced solver
        print("\n🔧 Initializing Advanced Clustering Solver...")
        solver = AdvancedClusteringSolver(data)
        
        # 3. Solve with clustering approach
        solution = solver.solve()
        
        if not solution:
            print("❌ No solution found!")
            return None, None
        
        # 4. Validation
        print("\n🔍 Running constraint validation...")
        validator = EnhancedConstraintValidator()
        is_valid, errors = validator.validate_solution(solution, coordinates)
        
        validation_report = validator.save_validation_report(
            solution, coordinates, 'clustering_validation_report.json'
        )
        
        # 5. Output formatting
        print("\n📤 Generating outputs...")
        formatter = EnhancedOutputFormatter()
        outputs = formatter.export_all_formats(solution, coordinates, validation_report)
        
        # 6. Display results
        print("\n✅ Advanced Clustering Optimization Complete!")
        print("=" * 60)
        
        summary = solution['summary']
        print(f"📈 PERFORMANCE SUMMARY:")
        print(f"   Students served: {summary['total_students_served']}/588")
        print(f"   Buses used: {summary['total_buses_used']}/15")
        print(f"   Total time: {summary['total_time_minutes']:.1f} minutes")
        print(f"   Avg capacity: {summary['average_capacity_utilization']:.1%}")
        
        print(f"\n🔍 CONSTRAINT COMPLIANCE:")
        print(f"   Overall: {validation_report['validation_status']}")
        print(f"   90-min compliance: {summary['routes_within_90min']}/{len(solution['routes'])} routes")
        print(f"   Routes exceeding 90min: {summary['routes_exceeding_90min']}")
        print(f"   Constraint satisfied: {'✅ YES' if summary['constraint_compliance'] else '❌ NO'}")
        
        print(f"\n🚌 ROUTE DETAILS:")
        for route in solution['routes']:
            time_status = "✅" if not route['exceeds_90_min'] else "❌"
            capacity_status = "✅" if route['capacity_utilization'] <= 1.0 else "❌"
            
            print(f"   {route['bus_id']}: {route['students_served']} students, "
                  f"{route['total_time_minutes']:.1f}min {time_status}, "
                  f"{route['capacity_utilization']:.1%} capacity {capacity_status}")
            
            # Show capacity violations
            if route['capacity_utilization'] > 1.0:
                excess = route['students_served'] - route['bus_capacity']
                print(f"      ⚠️  CAPACITY VIOLATION: {excess} students over limit")
        
        # 7. Save results
        output_path = Path("clustering_results.json")
        with open(output_path, 'w') as f:
            json.dump(solution, f, indent=2)
        
        print(f"\n💾 FILES GENERATED:")
        print(f"   📄 final_routes.csv - Route details")
        print(f"   🗺️  routes.geojson - Map visualization")
        print(f"   📊 compliance_report.json - Compliance analysis")
        print(f"   🔍 clustering_validation_report.json - Validation details")
        print(f"   💾 {output_path} - Complete solution")
        
        # 8. Final status with detailed violations
        print(f"\n📋 DETAILED VIOLATION REPORT:")
        if errors:
            for i, error in enumerate(errors, 1):
                print(f"   {i}. {error}")
        else:
            print("   ✅ No violations detected")
        
        if summary['constraint_compliance']:
            print(f"\n🎉 SUCCESS: All routes within 90-minute limit!")
        else:
            print(f"\n⚠️  WARNING: {summary['routes_exceeding_90min']} routes exceed 90 minutes")
        
        if is_valid:
            print(f"✅ All other constraints satisfied!")
        else:
            print(f"⚠️  {len(errors)} constraint violations need attention")
        
        return solution, validation_report
        
    except Exception as e:
        print(f"❌ Error in clustering optimization: {e}")
        import traceback
        traceback.print_exc()
        return None, None

if __name__ == "__main__":
    main()
