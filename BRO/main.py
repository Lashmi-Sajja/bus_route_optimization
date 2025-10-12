#!/usr/bin/env python3
"""
Bus Route Optimization - Master Execution Script
Person 7: Project Lead & Integration
"""

import sys
import json
from pathlib import Path
from solver.vrp_solver import VRPSolver
from output.solution_formatter import SolutionFormatter
from src.config.constraint_config import FORCE_ALL_BUSES

def validate_dependencies():
    """Validate that all necessary dependencies are available."""
    # This is a placeholder. In a real scenario, you might check for OR-Tools,
    # specific Python versions, or other critical libraries.
    print("✅ Dependencies validated (placeholder)")

def validate_data(data_path):
    """Validate the input data file."""
    if not Path(data_path).exists():
        raise FileNotFoundError(f"Data file not found: {data_path}")
    try:
        with open(data_path, 'r') as f:
            json.load(f)
    except json.JSONDecodeError:
        raise ValueError(f"Invalid JSON in data file: {data_path}")
    print(f"✅ Data validated: {data_path}")

def save_results(formatted_solution):
    """Save the formatted solution to a JSON file."""
    output_dir = Path("results")
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "optimized_routes.json"
    with open(output_path, 'w') as f:
        json.dump(formatted_solution, f, indent=4)
    print(f"✅ Results saved to {output_path}")

def display_summary(formatted_solution):
    """Display a summary of the optimization results."""
    summary = formatted_solution.get('summary', {})
    print("\n--- Optimization Summary ---")
    print(f"Total buses used: {summary.get('total_buses_used', 'N/A')}")
    print(f"Total students served: {summary.get('total_students', 'N/A')}")
    print(f"Average route time: {summary.get('average_route_time', 'N/A'):.1f} minutes")
    print("--------------------------")

def main():
    """Single command to run complete optimization pipeline"""
    
    # 1. Validate Environment
    validate_dependencies()
    
    # 2. Load and Validate Data
    data_path = "OR_Tools/final_model_data.json"
    validate_data(data_path)
    
    # 3. Run Optimization
    solver = VRPSolver(data_path)
    solution = solver.solve()
    
    if not solution:
        print("❌ No solution found by the solver.")
        sys.exit(1)

    # 4. Validate Bus Constraint
    if FORCE_ALL_BUSES:
        validate_all_buses_used(solution)
    
    # 5. Format and Export Results
    formatter = SolutionFormatter()
    formatted_solution = formatter.format(solution)
    
    # 6. Save Results
    save_results(formatted_solution)
    
    # 7. Display Summary
    display_summary(formatted_solution)
    
    return formatted_solution

def validate_all_buses_used(solution):
    """Ensure all 15 buses are used"""
    buses_used = solution['summary']['total_buses_used']
    if buses_used < 15:
        raise ValueError(f"Constraint violation: Only {buses_used}/15 buses used")
    print(f"✅ Bus constraint satisfied: {buses_used}/15 buses used")

if __name__ == "__main__":
    main()