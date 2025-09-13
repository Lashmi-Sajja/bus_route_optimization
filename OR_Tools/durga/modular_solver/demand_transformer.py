"""
Demand transformation module for bus routing optimization.
Handles "passenger unit" logic and split delivery transformation.
"""

import logging
from typing import Dict, List, Any, Tuple

logger = logging.getLogger(__name__)


class DataValidationError(Exception):
    """Raised when input data doesn't meet requirements"""
    pass


def validate_input_data(data: Dict[str, Any]) -> None:
    """Validate that input data contains required keys and structure."""
    required_keys = ['locations', 'time_matrix']
    for key in required_keys:
        if key not in data:
            raise DataValidationError(f"Missing required key: {key}")
    
    if not isinstance(data['locations'], list):
        raise DataValidationError("locations must be a list")
    
    if not isinstance(data['time_matrix'], list):
        raise DataValidationError("time_matrix must be a list")


def transform_demands_to_passenger_units(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Transform physical stops with multiple students into individual passenger units.
    
    Args:
        data: Dictionary containing locations with student counts and time matrix
    
    Returns:
        Dictionary with expanded demands, mapping, and time matrix
    """
    try:
        validate_input_data(data)
        
        locations = data['locations']
        time_matrix = data['time_matrix']
        
        # Extract student counts from locations
        expanded_demands = [0]  # Depot has 0 demand
        node_mapping = {}  # passenger_unit_id -> physical_stop_id
        reverse_mapping = {}  # physical_stop_id -> [passenger_unit_ids]
        
        current_unit_id = 1
        
        # Process each location (skip depot at index 0)
        for stop_id in range(1, len(locations)):
            location = locations[stop_id]
            
            # Get student count (default to 0 if not specified)
            student_count = 0
            if isinstance(location, dict):
                student_count = location.get('student_count', 0)
            elif isinstance(location, (int, float)):
                student_count = int(location)
            
            # Create passenger units for this stop
            passenger_unit_ids = []
            for _ in range(student_count):
                expanded_demands.append(1)  # Each passenger unit has demand 1
                node_mapping[current_unit_id] = stop_id
                passenger_unit_ids.append(current_unit_id)
                current_unit_id += 1
            
            reverse_mapping[stop_id] = passenger_unit_ids
        
        # Create expanded time matrix
        expanded_matrix = create_expanded_time_matrix(time_matrix, node_mapping, len(expanded_demands))
        
        result = {
            'expanded_demands': expanded_demands,
            'node_mapping': node_mapping,
            'reverse_mapping': reverse_mapping,
            'expanded_time_matrix': expanded_matrix,
            'original_locations': locations,
            'total_passenger_units': len(expanded_demands) - 1  # Exclude depot
        }
        
        logger.info(f"Transformed {len(locations)-1} stops into {len(expanded_demands)-1} passenger units")
        return result
        
    except Exception as e:
        logger.error(f"Error in demand transformation: {str(e)}")
        raise


def create_expanded_time_matrix(original_matrix: List[List[int]], 
                               node_mapping: Dict[int, int], 
                               total_nodes: int) -> List[List[int]]:
    """
    Create expanded time matrix for passenger units.
    
    Args:
        original_matrix: Original time matrix between physical stops
        node_mapping: Mapping from passenger unit to physical stop
        total_nodes: Total number of nodes including depot
    
    Returns:
        Expanded time matrix
    """
    expanded_matrix = []
    
    for from_node in range(total_nodes):
        row = []
        for to_node in range(total_nodes):
            # Get physical stop IDs
            from_stop = 0 if from_node == 0 else node_mapping[from_node]
            to_stop = 0 if to_node == 0 else node_mapping[to_node]
            
            # Use original time between physical stops
            if (from_stop < len(original_matrix) and 
                to_stop < len(original_matrix[from_stop])):
                time_value = original_matrix[from_stop][to_stop]
            else:
                time_value = 0
            
            row.append(time_value)
        expanded_matrix.append(row)
    
    return expanded_matrix


def get_transformation_summary(transformed_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Get summary of the transformation process.
    
    Args:
        transformed_data: Result from transform_demands_to_passenger_units
    
    Returns:
        Summary dictionary
    """
    return {
        'original_stops': len(transformed_data['original_locations']) - 1,
        'passenger_units': transformed_data['total_passenger_units'],
        'total_students': sum(transformed_data['expanded_demands']),
        'matrix_size': f"{len(transformed_data['expanded_time_matrix'])}x{len(transformed_data['expanded_time_matrix'][0])}"
    }
