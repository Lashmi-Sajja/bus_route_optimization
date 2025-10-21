#!/usr/bin/env python3
"""
Production Bus Route Optimizer
Single command to run complete optimization
"""

import sys
import json
from pathlib import Path

# Add paths
sys.path.append(str(Path(__file__).parent / "core"))
sys.path.append(str(Path(__file__).parent / "output"))
sys.path.append(str(Path(__file__).parent / "annual"))

def main():
    print("🚌 Production Bus Route Optimization System")
    print("=" * 60)
    
    # Step 1: Run master solver
    try:
        from master_solver import MasterSolver
        solver = MasterSolver()
        solution = solver.solve_all_methods()
        
        if solution:
            solver.save_master_results()
            print("✅ Optimization completed successfully")
        else:
            print("❌ Optimization failed")
            return False
            
    except Exception as e:
        print(f"❌ Solver error: {e}")
        return False
    
    # Step 2: Display results
    try:
        from display_master_results import display_master_results
        display_master_results()
        return True
        
    except Exception as e:
        print(f"❌ Display error: {e}")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
