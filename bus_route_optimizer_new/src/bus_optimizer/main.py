"""Main execution script for bus route optimization"""
import json
import pandas as pd
from pathlib import Path
from .data_loader import load_data
from .vrp_solver import VRPSolver
from .report_generator import generate_detailed_report, get_students_for_stop

def load_student_data():
    """Load student data for displaying student IDs"""
    try:
        df = pd.read_csv('data/student_data.csv')
        return df
    except:
        return pd.DataFrame()

def main(student_file="student_data.csv"):
    """Main optimization workflow"""
    print("🚌 Bus Route Optimization System")
    print("=" * 50)
    
    # Load student data and generate optimization
    print(f"📊 Loading data from {student_file}...")
    data = load_data(student_file)
    
    if data is None:
        print("❌ Failed to load data")
        return
    
    print(f"   Stops: {len(data['stops'])}")
    print(f"   Buses: {data['num_vehicles']}")
    print(f"   Bus capacities: {data['vehicle_capacities']}")
    
    # Run optimization
    solver = VRPSolver(data)
    solution = solver.solve()
    
    if solution is None:
        print("❌ Optimization failed")
        return
    
    # Store results
    output_path = Path("optimization_results.json")
    with open(output_path, 'w') as f:
        json.dump(solution, f, indent=2)
    
    # Display results as table only
    print("\n✅ Optimization Complete!")
    print("=" * 80)
    print("📊 ROUTE SUMMARY TABLE")
    print("=" * 80)
    print(f"{'Route':<10} {'Before':<8} {'After':<8} {'Saved':<8} {'Capacity':<10}")
    print("-" * 80)
    
    summary = solution['summary']
    total_original = 0
    total_optimized = 0
    
    # Show all 15 routes (including empty ones)
    for i in range(1, 16):
        if i <= len(solution['routes']):
            route = solution['routes'][i-1]
            stops_with_students = [stop for stop in route['stops'] if stop['students'] > 0]
            capacity = route.get('bus_capacity', 50)
            route_time = route['total_time_minutes']
            
            # Estimate original time for this route
            original_route_time = len(stops_with_students) * 12 if stops_with_students else 0
            time_saved = original_route_time - route_time
            
            total_original += original_route_time
            total_optimized += route_time
            
            print(f"Route_{i:<4} {original_route_time:<8.0f} {route_time:<8.0f} {time_saved:<8.0f} {capacity:<10}")
        else:
            # Empty route
            print(f"Route_{i:<4} {'0':<8} {'0':<8} {'0':<8} {'N/A':<10}")
    
    print("-" * 80)
    total_saved = total_original - total_optimized
    print(f"{'TOTAL':<10} {total_original:<8.0f} {total_optimized:<8.0f} {total_saved:<8.0f}")
    print(f"\nStudents served: {summary['total_students_served']} / 588")
    if summary['total_students_served'] < 588:
        missing = 588 - summary['total_students_served']
        print(f"⚠️  WARNING: {missing} students not assigned to any route!")
    print(f"Buses used: {summary['total_buses_used']}")
    print(f"Average capacity: {summary['average_capacity_utilization']:.1%}")
    
    # Generate detailed report file with ALL student details
    generate_detailed_report(solution)
