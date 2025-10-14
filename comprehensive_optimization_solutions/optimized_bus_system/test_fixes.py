#!/usr/bin/env python3
"""
Quick test of constraint fixes without OR-Tools dependency
"""

# Mock solution data matching your current output
mock_solution = {
    'routes': [
        {'bus_id': 'Route_3', 'students_served': 51, 'bus_capacity': 50, 'total_time_minutes': 129},
        {'bus_id': 'Route_5', 'students_served': 51, 'bus_capacity': 50, 'total_time_minutes': 139},
        {'bus_id': 'Route_11', 'students_served': 51, 'bus_capacity': 50, 'total_time_minutes': 158},
        {'bus_id': 'Route_2', 'students_served': 33, 'bus_capacity': 33, 'total_time_minutes': 186},
    ],
    'summary': {
        'total_buses_used': 4,
        'total_students_served': 186,
        'total_time_minutes': 612,
        'average_capacity_utilization': 1.0
    }
}

# Test constraint validator
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from bus_optimizer.constraint_validator import ConstraintValidator

def test_constraints():
    print("🧪 Testing Constraint Validation...")
    
    validator = ConstraintValidator(max_route_time=90)
    is_valid, errors = validator.validate_solution(mock_solution)
    
    print(f"\n✅ Solution Valid: {is_valid}")
    if errors:
        print("❌ Constraint Violations Found:")
        for error in errors:
            print(f"   - {error}")
    else:
        print("✅ No violations detected")

if __name__ == "__main__":
    test_constraints()
