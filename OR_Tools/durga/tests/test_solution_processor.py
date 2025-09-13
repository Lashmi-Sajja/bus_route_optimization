"""
Unit tests for solution processor module.
"""

import unittest
from unittest.mock import Mock, patch
from modular_solver.solution_processor import process_and_print_solution, validate_solution


class TestSolutionProcessor(unittest.TestCase):
    
    def setUp(self):
        self.mock_manager = Mock()
        self.mock_routing = Mock()
        self.mock_solution = Mock()
        
        self.sample_data = {
            'demands': [0, 10, 15, 20],
            'locations': [
                {'name': 'Depot'},
                {'name': 'Stop A'},
                {'name': 'Stop B'},
                {'name': 'Stop C'}
            ],
            'distance_matrix': [
                [0, 5, 10, 15],
                [5, 0, 8, 12],
                [10, 8, 0, 6],
                [15, 12, 6, 0]
            ]
        }
    
    def test_validate_solution_valid(self):
        """Test validation with valid solution."""
        self.assertTrue(validate_solution(self.mock_solution))
    
    def test_validate_solution_none(self):
        """Test validation with None solution."""
        self.assertFalse(validate_solution(None))
    
    @patch('builtins.print')
    def test_process_solution_no_solution(self, mock_print):
        """Test processing when no solution is found."""
        result = process_and_print_solution(self.sample_data, self.mock_manager, self.mock_routing, None)
        
        self.assertEqual(result['status'], 'error')
        self.assertEqual(result['routes'], [])
        self.assertEqual(result['message'], 'No solution found')
    
    @patch('builtins.print')
    def test_process_solution_valid(self, mock_print):
        """Test processing with valid solution."""
        # Mock routing behavior
        self.mock_routing.vehicles.return_value = 1
        self.mock_routing.Start.return_value = 0
        self.mock_routing.IsStart.return_value = True
        self.mock_routing.IsEnd.side_effect = [False, False, True]
        self.mock_routing.NextVar.return_value.Value.side_effect = [1, 2]
        
        # Mock manager behavior
        self.mock_manager.IndexToNode.side_effect = [0, 1, 2]
        
        result = process_and_print_solution(self.sample_data, self.mock_manager, self.mock_routing, self.mock_solution)
        
        self.assertEqual(result['status'], 'success')
        self.assertGreater(len(result['routes']), 0)
        self.assertIn('metrics', result)
    
    @patch('builtins.print')
    def test_process_solution_with_error(self, mock_print):
        """Test processing when an error occurs."""
        self.mock_routing.vehicles.side_effect = Exception("Test error")
        
        result = process_and_print_solution(self.sample_data, self.mock_manager, self.mock_routing, self.mock_solution)
        
        self.assertEqual(result['status'], 'error')
        self.assertIn('Test error', result['message'])


if __name__ == '__main__':
    unittest.main()
