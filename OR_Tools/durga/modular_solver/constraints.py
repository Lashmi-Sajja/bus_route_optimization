"""
Constraints module for bus routing optimization.
Handles capacity constraints and other routing restrictions.
"""

import logging
from typing import Dict, List, Any
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

logger = logging.getLogger(__name__)


class DataValidationError(Exception):
    """Raised when input data doesn't meet requirements"""
    pass


def validate_data_structure(data: Dict[str, Any]) -> None:
    """Validate that data contains required keys for constraints."""
    required_keys = ['vehicle_capacities', 'demands']
    for key in required_keys:
        if key not in data:
            raise DataValidationError(f"Missing required key: {key}")
    
    if not isinstance(data['demands'], list):
        raise DataValidationError("demands must be a list")
    
    if not isinstance(data['vehicle_capacities'], list):
        raise DataValidationError("vehicle_capacities must be a list")


def add_capacity_constraint(routing, data: Dict[str, Any], manager) -> None:
    """
    Add capacity constraint to the routing model.
    
    Args:
        routing: OR-Tools routing model
        data: Dictionary containing demands and vehicle capacities
        manager: OR-Tools index manager
    """
    try:
        # Validate input data
        validate_data_structure(data)
        
        demands = data['demands']
        vehicle_capacities = data['vehicle_capacities']
        
        # Handle edge cases
        if not demands:
            logger.warning("Empty demands list provided, using zero demand")
            demands = [0]
        
        if any(cap <= 0 for cap in vehicle_capacities):
            logger.warning("Zero or negative vehicle capacity detected")
        
        def demand_callback(from_index):
            """Returns the demand of the node."""
            from_node = manager.IndexToNode(from_index)
            return demands[from_node] if from_node < len(demands) else 0
        
        # Register the callback with the routing model
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        
        # Add capacity dimension
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            vehicle_capacities,  # vehicle maximum capacities
            True,  # start cumul to zero
            'Capacity'
        )
        
        logger.info("Capacity constraint added successfully")
        
    except Exception as e:
        logger.error(f"Failed to add capacity constraint: {str(e)}")
        raise
