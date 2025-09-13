"""
Core routing model setup for bus optimization.
Handles OR-Tools RoutingIndexManager and RoutingModel initialization.
"""

from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp


def create_routing_model(transformed_data):
    """
    Create and configure the OR-Tools routing model.
    
    Args:
        transformed_data: Dict containing:
            - time_matrix: 2D list of travel times between locations
            - num_vehicles: Number of buses
            - depot: Depot location index
            - demands: List of passenger demands per location
    
    Returns:
        tuple: (manager, routing, transit_callback_index)
    """
    time_matrix = transformed_data['time_matrix']
    num_vehicles = transformed_data['num_vehicles']
    depot = transformed_data['depot']
    
    # Create routing index manager
    manager = pywrapcp.RoutingIndexManager(
        len(time_matrix), num_vehicles, depot
    )
    
    # Create routing model
    routing = pywrapcp.RoutingModel(manager)
    
    # Create and register transit callback
    transit_callback_index = routing.RegisterTransitCallback(
        lambda from_index, to_index: _transit_callback(
            from_index, to_index, time_matrix, manager
        )
    )
    
    # Set cost of travel
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    return manager, routing, transit_callback_index


def _transit_callback(from_index, to_index, time_matrix, manager):
    """
    Calculate travel time between two locations.
    
    Args:
        from_index: OR-Tools node index for origin
        to_index: OR-Tools node index for destination
        time_matrix: 2D matrix of travel times
        manager: RoutingIndexManager instance
    
    Returns:
        int: Travel time between locations
    """
    from_node = manager.IndexToNode(from_index)
    to_node = manager.IndexToNode(to_index)
    return time_matrix[from_node][to_node]
