#!/usr/bin/env python3
"""Annual Bus Route Optimization Runner"""
import json
import sys
from pathlib import Path

import config
from data_validator import validate_student_data, validate_locations_file
from demand_calculator import calculate_stop_demands, load_bus_capacities
from optimized_data_loader import load_travel_matrix_data
from fast_vrp_solver import FastVRPSolver

def main():
    print(f"🚌 Annual Bus Route Optimization - {config.CURRENT_YEAR}")
    print("=" * 60)
    
    # Step 1: Validate data
    print("\n📋 Step 1: Data Validation")
    if not validate_student_data(config.STUDENT_DATA_FILE):
        print("❌ Student data validation failed!")
        return False
    
    if not validate_locations_file():
        print("❌ Locations validation failed!")
        return False
    
    # Step 2: Calculate demands
    print("\n📊 Step 2: Demand Calculation")
    demands = calculate_stop_demands(config.STUDENT_DATA_FILE)
    if not demands:
        print("❌ No student demands calculated!")
        return False
    
    capacities = load_bus_capacities()
    
    # Step 3: Load travel data
    print("\n🗺️  Step 3: Loading Travel Matrix")
    try:
        travel_data = load_travel_matrix_data()
        print(f"   ✅ Travel matrix loaded: {len(travel_data['stops'])} locations")
    except Exception as e:
        print(f"❌ Error loading travel data: {e}")
        return False
    
    # Step 4: Run optimization
    print("\n🔄 Step 4: Route Optimization")
    try:
        solver = FastVRPSolver(travel_data)
        solution = solver.solve()
        
        if not solution:
            print("❌ No solution found!")
            return False
        
        print("✅ Optimization completed successfully!")
        
    except Exception as e:
        print(f"❌ Optimization error: {e}")
        return False
    
    # Step 5: Save results
    print("\n💾 Step 5: Saving Results")
    try:
        with open(config.RESULTS_FILE, 'w') as f:
            json.dump(solution, f, indent=2)
        print(f"   ✅ Results saved to: {config.RESULTS_FILE}")
        
    except Exception as e:
        print(f"❌ Error saving results: {e}")
        return False
    
    # Step 6: Display summary
    print("\n📈 Step 6: Solution Summary")
    summary = solution.get('summary', {})
    print(f"   Buses used: {summary.get('total_buses_used', 'N/A')}")
    print(f"   Students served: {summary.get('total_students_served', 'N/A')}")
    print(f"   Total time: {summary.get('total_time_minutes', 'N/A'):.0f} minutes")
    
    print(f"\n✅ Annual optimization complete for {config.CURRENT_YEAR}!")
    print(f"📄 View detailed results: python display_with_time.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
