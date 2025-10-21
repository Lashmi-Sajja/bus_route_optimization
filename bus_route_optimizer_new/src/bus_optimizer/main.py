"""Main execution script for bus route optimization"""
import json
from pathlib import Path
from .data_loader import load_data
from .vrp_solver import VRPSolver
from .constraint_validator import ConstraintValidator

def main(student_file="student_data.csv"):
    """Run bus route optimization"""
    print("🚌 Bus Route Optimization System")
    print("=" * 50)
    
    # Load and process data from BRO data files
    print(f"📊 Loading data from {student_file}...")
    try:
        data = load_data(student_file)
        print(f"   Stops: {len(data['stops'])}")
        print(f"   Buses: {data['num_vehicles']}")
        print(f"   Bus capacities: {data['vehicle_capacities']}")
        print(f"   Total demand: {sum(data['demands'])} students")
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return
    
    # Solve optimization
    print("\n🔄 Solving optimization...")
    solver = VRPSolver(data)
    solution = solver.solve()
    
    if not solution:
        print("❌ No solution found!")
        return
    
    # Validate constraints with ACTUAL bus capacities
    validator = ConstraintValidator()
    is_valid, errors = validator.validate_solution_with_capacities(solution, data['vehicle_capacities'])
    if not is_valid:
        print("⚠️  Constraint violations:")
        for error in errors:
            print(f"   - {error}")
    else:
        print("✅ All constraints satisfied!")
    
    # Display results
    print("\n✅ Optimization Complete!")
    print("=" * 50)
    
    summary = solution['summary']
    print(f"📈 Summary:")
    print(f"   Buses used: {summary['total_buses_used']}")
    print(f"   Students served: {summary['total_students_served']}")
    print(f"   Total time: {summary['total_time_minutes']} minutes")
    print(f"   Average capacity: {summary['average_capacity_utilization']:.1%}")
    
    print(f"\n🚌 Route Details:")
    for route in solution['routes']:
        print(f"   {route['bus_id']}: {route['students_served']} students, "
              f"{route['total_time_minutes']} min, {route['capacity_utilization']:.1%} capacity")
        stops_str = " → ".join([s['stop'] for s in route['stops']])
        print(f"      Route: {stops_str}")
    
    # Save results
    output_path = Path("optimization_results.json")
    with open(output_path, 'w') as f:
        json.dump(solution, f, indent=2)
    print(f"\n💾 Results saved to {output_path}")

if __name__ == "__main__":
    main()
