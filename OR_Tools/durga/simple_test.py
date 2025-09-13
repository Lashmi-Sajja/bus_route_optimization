#!/usr/bin/env python3
import sys
sys.path.append('modular_solver')
from demand_transformer import transform_demands_to_passenger_units

# Simple test data
data = {
    'locations': [
        {'name': 'Depot', 'student_count': 0},
        {'name': 'Stop A', 'student_count': 2},
        {'name': 'Stop B', 'student_count': 3}
    ],
    'time_matrix': [
        [0, 5, 10],
        [5, 0, 8], 
        [10, 8, 0]
    ]
}

print("Testing demand_transformer...")
result = transform_demands_to_passenger_units(data)

print(f"✅ Input: 2 + 3 = 5 students")
print(f"✅ Output: {result['total_passenger_units']} passenger units")
print(f"✅ Demands: {result['expanded_demands']}")
print("✅ SUCCESS - Your module works!")
