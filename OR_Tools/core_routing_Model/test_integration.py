"""
Test integration between demand transformer and routing model builder.
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'durga'))

from modular_solver.demand_transformer import transform_demands_to_passenger_units
from routing_model_builder import create_routing_model


def test_basic_integration():
    """Test basic integration with sample data."""
    
    # Sample data (similar to what Person 1 would provide)
    sample_data = {
        'locations': [
            {'name': 'Depot', 'student_count': 0},  # Depot
            {'name': 'Stop A', 'student_count': 3},  # 3 students
            {'name': 'Stop B', 'student_count': 2},  # 2 students
            {'name': 'Stop C', 'student_count': 1}   # 1 student
        ],
        'time_matrix': [
            [0, 10, 15, 20],  # From depot
            [10, 0, 8, 12],   # From stop A
            [15, 8, 0, 6],    # From stop B
            [20, 12, 6, 0]    # From stop C
        ]
    }
    
    # Transform data using Person 2's module
    transformed_data = transform_demands_to_passenger_units(sample_data)
    
    # Create routing model using your module
    manager, routing, transit_callback_index = create_routing_model(transformed_data)
    
    print("✓ Integration test passed!")
    print(f"  - Original stops: {len(sample_data['locations'])-1}")
    print(f"  - Passenger units: {len(transformed_data['expanded_demands'])-1}")
    print(f"  - Matrix size: {len(transformed_data['expanded_time_matrix'])}x{len(transformed_data['expanded_time_matrix'][0])}")
    print(f"  - Routing model created with {manager.GetNumberOfVehicles()} vehicles")


if __name__ == "__main__":
    test_basic_integration()
