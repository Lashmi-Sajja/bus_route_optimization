"""Main bus route optimization system for student drop-off allocation"""
import json
from pathlib import Path
from .student_allocation_loader import StudentAllocationLoader
from .route_planner import RoutePlanner

def main():
    """Main function for bus route optimization"""
    print("🚌 Bus Route Drop-off Optimization System")
    print("=" * 50)
    
    # Initialize components
    loader = StudentAllocationLoader()
    planner = RoutePlanner(bus_capacity=50, num_buses=15)
    
    # Load data
    print("📊 Loading data...")
    student_allocations = loader.load_student_allocations()
    stop_coordinates = loader.load_stop_coordinates()
    travel_times = loader.load_travel_matrix()
    
    print(f"   Students: {len(student_allocations)}")
    print(f"   Stops: {len(stop_coordinates)}")
    print(f"   Buses: 15")
    
    # Plan routes
    print("\n🔄 Planning drop-off routes...")
    routes = planner.plan_drop_off_routes(
        student_allocations, stop_coordinates, travel_times
    )
    
    # Validate results
    validation = planner.validate_allocation(routes)
    
    # Display results
    print("\n✅ Route Planning Complete!")
    print("=" * 50)
    
    # Summary statistics
    total_students = sum(route['students_served'] for route in routes.values())
    total_time = sum(route['terminus_time_minutes'] for route in routes.values())
    avg_capacity = sum(route['capacity_utilization'] for route in routes.values()) / len(routes)
    
    print(f"📈 Summary:")
    print(f"   Buses used: {len(routes)}")
    print(f"   Students served: {total_students}")
    print(f"   Total terminus time: {total_time:.1f} minutes")
    print(f"   Average capacity: {avg_capacity:.1%}")
    
    # Validation status
    print(f"\n🔍 Validation:")
    for check, passed in validation.items():
        status = "✅" if passed else "❌"
        print(f"   {check}: {status}")
    
    # Route details
    print(f"\n🚌 Route Details:")
    for bus_id, route_data in routes.items():
        print(f"   {bus_id}: {route_data['students_served']} students, "
              f"{route_data['terminus_time_minutes']:.0f} min, "
              f"{route_data['capacity_utilization']:.1%} capacity")
        
        route_str = " → ".join(["COLLEGE CAMPUS"] + route_data['route'])
        print(f"      Route: {route_str}")
    
    # Export results
    output_file = "drop_off_optimization_results.json"
    export_results(routes, student_allocations, validation, output_file)
    print(f"\n💾 Results exported to: {output_file}")
    
    return routes

def export_results(routes, student_allocations, validation, filename):
    """Export optimization results to JSON"""
    results = {
        "system_type": "student_drop_off_allocation",
        "routes": [],
        "summary": {
            "total_buses_used": len(routes),
            "total_students_served": sum(route['students_served'] for route in routes.values()),
            "total_terminus_time_minutes": sum(route['terminus_time_minutes'] for route in routes.values()),
            "average_capacity_utilization": sum(route['capacity_utilization'] for route in routes.values()) / len(routes) if routes else 0
        },
        "validation": validation,
        "student_allocations": student_allocations
    }
    
    for bus_id, route_data in routes.items():
        route_info = {
            "bus_id": bus_id,
            "route_sequence": ["COLLEGE CAMPUS"] + route_data['route'],
            "terminus_time_minutes": route_data['terminus_time_minutes'],
            "students_served": route_data['students_served'],
            "capacity_utilization": route_data['capacity_utilization'],
            "stop_details": route_data['student_details']
        }
        results["routes"].append(route_info)
    
    with open(filename, 'w') as f:
        json.dump(results, f, indent=2)

if __name__ == "__main__":
    main()
