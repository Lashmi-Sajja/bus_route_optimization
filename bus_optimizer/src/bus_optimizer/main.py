"""Main execution script for bus route optimization"""
import json
from pathlib import Path
from .data_loader import load_data
from .vrp_solver import VRPSolver

def main():
    """Run bus route optimization"""
    # Load data from BRO's final model data
    data_path = Path(__file__).parent.parent.parent.parent / "BRO" / "OR_Tools" / "final_model_data.json"
    
    if not data_path.exists():
        print(f"❌ Data file not found: {data_path}")
        return
    
    print("🚌 Bus Route Optimization System")
    print("=" * 50)
    
    # Load and process data
    print("📊 Loading data...")
    data = load_data(data_path)
    print(f"   Stops: {len(data['stops'])}")
    print(f"   Buses: {data['num_vehicles']}")
    print(f"   Total demand: {sum(data['demands'])} students")
    
    # Solve optimization
    print("\n🔄 Solving optimization...")
    solver = VRPSolver(data)
    solution = solver.solve()
    
    if not solution:
        print("❌ No solution found!")
        return
    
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
