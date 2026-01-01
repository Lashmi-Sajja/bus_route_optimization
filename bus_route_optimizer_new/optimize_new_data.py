#!/usr/bin/env python3
"""Optimize routes with new student data file"""
import sys
import json
import pandas as pd
from fast_vrp_solver import FastVRPSolver

def load_data_with_file(student_file):
    """Load optimization data with custom student file"""
    # Load travel matrix (unchanged)
    with open('travel_matrix.json', 'r') as f:
        matrix_data = json.load(f)
    
    # Load new student data
    students_df = pd.read_csv(student_file)
    
    # Count students per stop
    student_counts = students_df['halt'].value_counts().to_dict()
    
    # Create demands array
    locations = matrix_data['locations']
    demands = [0] * len(locations)
    
    for i, location in enumerate(locations):
        if location in student_counts:
            demands[i] = student_counts[location]
    
    return {
        'time_matrix': matrix_data['distance_matrix'],
        'stops': locations,
        'demands': demands,
        'num_vehicles': 15,
        'vehicle_capacities': [39] * 15,
        'depot': 0,
        'total_students': sum(demands)
    }

def main():
    if len(sys.argv) != 2:
        print("Usage: python optimize_new_data.py <student_data_file.csv>")
        print("Example: python optimize_new_data.py new_students_2025.csv")
        sys.exit(1)
    
    student_file = sys.argv[1]
    
    print(f"🚌 Optimizing routes with: {student_file}")
    
    # Load data
    data = load_data_with_file(student_file)
    print(f"   Students: {data['total_students']}")
    print(f"   Stops: {len(data['stops'])}")
    
    # Optimize
    solver = FastVRPSolver(data)
    solution = solver.solve()
    
    if solution:
        # Save results
        output_file = f"optimization_results_{student_file.replace('.csv', '')}.json"
        with open(output_file, 'w') as f:
            json.dump(solution, f, indent=2)
        
        print(f"✅ Optimization complete!")
        print(f"   Routes: {len(solution['routes'])}")
        print(f"   Students served: {solution['summary']['total_students_served']}")
        print(f"   Results saved: {output_file}")
        
        # Display summary
        for route in solution['routes']:
            print(f"   {route['bus_id']}: {route['students_served']} students, {route['total_time_minutes']:.1f}min")
    else:
        print("❌ No solution found!")

if __name__ == "__main__":
    main()
