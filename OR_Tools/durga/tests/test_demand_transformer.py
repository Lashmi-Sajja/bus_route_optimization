"""
Unit tests for demand transformer module.
"""

import unittest
from modular_solver.demand_transformer import (
    transform_demands_to_passenger_units, 
    get_transformation_summary,
    DataValidationError
)


class TestDemandTransformer(unittest.TestCase):
    
    def setUp(self):
        self.sample_data = {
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
    
    def test_transform_basic_case(self):
        """Test basic transformation with 2 and 3 students."""
        result = transform_demands_to_passenger_units(self.sample_data)
        
        # Check expanded demands: [0, 1, 1, 1, 1, 1] (depot + 2 + 3 students)
        expected_demands = [0, 1, 1, 1, 1, 1]
        self.assertEqual(result['expanded_demands'], expected_demands)
        
        # Check total passenger units
        self.assertEqual(result['total_passenger_units'], 5)
        
        # Check node mapping
        self.assertEqual(result['node_mapping'][1], 1)  # First unit maps to stop 1
        self.assertEqual(result['node_mapping'][3], 2)  # Third unit maps to stop 2
    
    def test_expanded_matrix_size(self):
        """Test that expanded matrix has correct dimensions."""
        result = transform_demands_to_passenger_units(self.sample_data)
        matrix = result['expanded_time_matrix']
        
        # Should be 6x6 (depot + 5 passenger units)
        self.assertEqual(len(matrix), 6)
        self.assertEqual(len(matrix[0]), 6)
    
    def test_transformation_summary(self):
        """Test transformation summary generation."""
        result = transform_demands_to_passenger_units(self.sample_data)
        summary = get_transformation_summary(result)
        
        self.assertEqual(summary['original_stops'], 2)
        self.assertEqual(summary['passenger_units'], 5)
        self.assertEqual(summary['total_students'], 5)
    
    def test_missing_data_validation(self):
        """Test validation with missing required keys."""
        invalid_data = {'locations': []}
        
        with self.assertRaises(DataValidationError):
            transform_demands_to_passenger_units(invalid_data)
    
    def test_zero_students(self):
        """Test handling of stops with zero students."""
        data_with_zero = {
            'locations': [
                {'name': 'Depot', 'student_count': 0},
                {'name': 'Stop A', 'student_count': 0}
            ],
            'time_matrix': [[0, 5], [5, 0]]
        }
        
        result = transform_demands_to_passenger_units(data_with_zero)
        
        # Should only have depot
        self.assertEqual(result['expanded_demands'], [0])
        self.assertEqual(result['total_passenger_units'], 0)


if __name__ == '__main__':
    unittest.main()
