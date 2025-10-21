"""Enhanced main execution script with full compliance requirements"""
import json
import pandas as pd
from pathlib import Path
from enhanced_vrp_solver import EnhancedVRPSolver
from constraint_validator_enhanced import EnhancedConstraintValidator
from output_formatter_enhanced import EnhancedOutputFormatter

def load_enhanced_data():
    """Load ALL coordinates data for full-scale optimization"""
    print("📊 Loading enhanced data (ALL 157 coordinates)...")
    
    # Use enhanced data loader for ALL coordinates
    from enhanced_data_loader import load_all_coordinates_data
    data = load_all_coordinates_data()
    
    # Load coordinates for validation
    coords_df = pd.read_csv('locations_with_coords.csv')
    coordinates = coords_df.to_dict('records')
    
    print(f"   Stops: {len(data['stops'])}")
    print(f"   Students: {data['total_students']}")
    print(f"   Buses: {data['num_vehicles']}")
    print(f"   Coordinates loaded: {len(coordinates)}")
    
    return data, coordinates

def main():
    """Enhanced main execution with full compliance"""
    print("🚌 Enhanced Bus Route Optimization System")
    print("=" * 60)
    print("🎯 Target: 588 students, 159 stops, <90min routes")
    print("=" * 60)
    
    try:
        # 1. Load enhanced data
        data, coordinates = load_enhanced_data()
        
        # 2. Initialize enhanced solver
        print("\n🔧 Initializing enhanced VRP solver...")
        solver = EnhancedVRPSolver(data)
        
        # 3. Solve with road network and constraints
        print("\n🔄 Starting optimization (may take up to 1 hour)...")
        solution = solver.solve()
        
        if not solution:
            print("❌ No solution found!")
            return
        
        # 4. Enhanced validation
        print("\n🔍 Running enhanced constraint validation...")
        validator = EnhancedConstraintValidator()
        is_valid, errors = validator.validate_solution(solution, coordinates)
        
        # Generate detailed validation report
        validation_report = validator.save_validation_report(
            solution, coordinates, 'enhanced_validation_report.json'
        )
        
        # 5. Enhanced output formatting
        print("\n📤 Generating compliance outputs...")
        formatter = EnhancedOutputFormatter()
        
        # Export all required formats
        outputs = formatter.export_all_formats(solution, coordinates, validation_report)
        
        # 6. Display enhanced results
        print("\n✅ Enhanced Optimization Complete!")
        print("=" * 60)
        
        summary = solution['summary']
        print(f"📈 PERFORMANCE SUMMARY:")
        print(f"   Students served: {summary['total_students_served']}/588")
        print(f"   Buses used: {summary['total_buses_used']}/15")
        print(f"   Total time: {summary['total_time_minutes']:.1f} minutes")
        print(f"   Avg capacity: {summary['average_capacity_utilization']:.1%}")
        
        print(f"\n🔍 COMPLIANCE STATUS:")
        print(f"   Overall: {validation_report['validation_status']}")
        print(f"   90-min compliance: {validation_report['summary']['routes_within_time_limit']}/{len(solution['routes'])} routes")
        print(f"   Spatial violations: {validation_report['summary']['spatial_violations']}")
        print(f"   Capacity violations: {validation_report['summary']['capacity_violations']}")
        
        print(f"\n🚌 ROUTE DETAILS:")
        for route in solution['routes']:
            time_status = "✅" if route['total_time_minutes'] <= 90 else "❌"
            print(f"   {route['bus_id']}: {route['students_served']} students, "
                  f"{route['total_time_minutes']:.1f}min {time_status}, "
                  f"{route['capacity_utilization']:.1%} capacity")
        
        # 7. Save enhanced results
        output_path = Path("enhanced_optimization_results.json")
        with open(output_path, 'w') as f:
            json.dump(solution, f, indent=2)
        
        print(f"\n💾 FILES GENERATED:")
        print(f"   📄 final_routes.csv - Route details with ETA")
        print(f"   🗺️  routes.geojson - Interactive map data")
        print(f"   📊 compliance_report.json - Full compliance analysis")
        print(f"   🔍 enhanced_validation_report.json - Detailed validation")
        print(f"   💾 {output_path} - Complete solution data")
        
        # 8. Compliance check
        if is_valid:
            print(f"\n🎉 SUCCESS: All constraints satisfied!")
        else:
            print(f"\n⚠️  WARNING: {len(errors)} constraint violations detected")
            print("   Check validation report for details")
        
        return solution, validation_report
        
    except Exception as e:
        print(f"❌ Error in enhanced optimization: {e}")
        import traceback
        traceback.print_exc()
        return None, None

if __name__ == "__main__":
    main()
