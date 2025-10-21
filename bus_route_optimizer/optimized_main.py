"""Optimized main execution using pre-computed travel matrix"""
import json
import pandas as pd
from pathlib import Path
from optimized_data_loader import load_travel_matrix_data
from fast_vrp_solver import FastVRPSolver
from constraint_validator_enhanced import EnhancedConstraintValidator
from output_formatter_enhanced import EnhancedOutputFormatter

def main():
    """Optimized main execution with travel_matrix.json"""
    print("🚌 Optimized Bus Route Optimization System")
    print("=" * 60)
    print("🎯 Target: 588 students, 159 stops, <90min routes")
    print("⚡ Using pre-computed travel matrix for speed")
    print("=" * 60)
    
    try:
        # 1. Load optimized data
        print("\n📊 Loading optimized data...")
        data = load_travel_matrix_data()
        
        # Load coordinates for validation
        try:
            coords_df = pd.read_csv('data/locations_with_coords.csv')
            coordinates = coords_df.to_dict('records')
        except:
            coordinates = []
            print("   Warning: Could not load coordinates for validation")
        
        # 2. Initialize fast solver
        print("\n🔧 Initializing fast VRP solver...")
        solver = FastVRPSolver(data)
        
        # 3. Solve with pre-computed matrix
        solution = solver.solve()
        
        if not solution:
            print("❌ No solution found!")
            return None, None
        
        # 4. Enhanced validation
        print("\n🔍 Running constraint validation...")
        validator = EnhancedConstraintValidator()
        is_valid, errors = validator.validate_solution(solution, coordinates)
        
        # Generate validation report
        validation_report = validator.save_validation_report(
            solution, coordinates, 'optimized_validation_report.json'
        )
        
        # 5. Enhanced output formatting
        print("\n📤 Generating compliance outputs...")
        formatter = EnhancedOutputFormatter()
        
        # Export all required formats
        outputs = formatter.export_all_formats(solution, coordinates, validation_report)
        
        # 6. Display results
        print("\n✅ Optimized Route Optimization Complete!")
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
            time_status = route['time_constraint_status']
            print(f"   {route['bus_id']}: {route['students_served']} students, "
                  f"{route['total_time_minutes']:.1f}min {time_status}, "
                  f"{route['capacity_utilization']:.1%} capacity")
        
        # 7. Save results
        output_path = Path("optimized_results.json")
        with open(output_path, 'w') as f:
            json.dump(solution, f, indent=2)
        
        print(f"\n💾 FILES GENERATED:")
        print(f"   📄 final_routes.csv - Route details with ETA")
        print(f"   🗺️  routes.geojson - Interactive map data")
        print(f"   📊 compliance_report.json - Full compliance analysis")
        print(f"   🔍 optimized_validation_report.json - Detailed validation")
        print(f"   💾 {output_path} - Complete solution data")
        
        # 8. Final compliance check
        if summary['constraint_compliance']:
            print(f"\n🎉 SUCCESS: All routes within 90-minute limit!")
        else:
            print(f"\n⚠️  WARNING: {summary['routes_exceeding_90min']} routes exceed 90 minutes")
        
        if is_valid:
            print(f"✅ All other constraints satisfied!")
        else:
            print(f"⚠️  {len(errors)} additional constraint violations detected")
        
        return solution, validation_report
        
    except Exception as e:
        print(f"❌ Error in optimized system: {e}")
        import traceback
        traceback.print_exc()
        return None, None

if __name__ == "__main__":
    main()
