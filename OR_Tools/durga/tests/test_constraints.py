"""
Unit tests for constraints module.
"""

import unittest
from unittest.mock import Mock, MagicMock
from modular_solver.constraints import add_capacity_constraint, validate_data_structure, DataValidationError


class TestConstraints(unittest.TestCase):
    
    def setUp(self):
        self.mock_routing = Mock()
        self.mock_manager = Mock()
        self.valid_data = {
            'demands': [0, 10, 15, 20],
            'vehicle_capacities': [50, 60]
        }
    
    def test_validate_data_structure_valid(self):
        """Test validation with valid data structure."""
        validate_data_structure(self.valid_data)  # Should not raise
    
    def test_validate_data_structure_missing_demands(self):
        """Test validation fails when demands key is missing."""
        invalid_data = {'vehicle_capacities': [50]}
        with self.assertRaises(DataValidationError):
            validate_data_structure(invalid_data)
    
    def test_validate_data_structure_missing_capacities(self):
        """Test validation fails when vehicle_capacities key is missing."""
        invalid_data = {'demands': [0, 10]}
        with self.assertRaises(DataValidationError):
            validate_data_structure(invalid_data)
    
    def test_add_capacity_constraint_valid_data(self):
        """Test adding capacity constraint with valid data."""
        self.mock_routing.RegisterUnaryTransitCallback.return_value = 1
        
        add_capacity_constraint(self.mock_routing, self.valid_data, self.mock_manager)
        
        self.mock_routing.RegisterUnaryTransitCallback.assert_called_once()
        self.mock_routing.AddDimensionWithVehicleCapacity.assert_called_once()
    
    def test_add_capacity_constraint_empty_demands(self):
        """Test handling of empty demands list."""
        data_with_empty_demands = {
            'demands': [],
            'vehicle_capacities': [50]
        }
        self.mock_routing.RegisterUnaryTransitCallback.return_value = 1
        
        add_capacity_constraint(self.mock_routing, data_with_empty_demands, self.mock_manager)
        
        self.mock_routing.RegisterUnaryTransitCallback.assert_called_once()
    
    def test_add_capacity_constraint_zero_capacity(self):
        """Test handling of zero capacity vehicles."""
        data_with_zero_capacity = {
            'demands': [0, 10],
            'vehicle_capacities': [0, 50]
        }
        self.mock_routing.RegisterUnaryTransitCallback.return_value = 1
        
        add_capacity_constraint(self.mock_routing, data_with_zero_capacity, self.mock_manager)
        
        self.mock_routing.RegisterUnaryTransitCallback.assert_called_once()


if __name__ == '__main__':
    unittest.main()
