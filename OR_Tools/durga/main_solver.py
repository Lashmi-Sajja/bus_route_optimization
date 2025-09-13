"""
Main solver connecting data files to modular solver components.
"""

from ortools.constraint_solver import routing_enums_pb2, pywrapcp
from modular_solver.data_loader import load_routing_data
from modular_solver.constraints import add_capacity_constraint
from modular_solver.solution_processor import process_and_print_solution

def solve_bus_routing():
    """Solve bus routing with loaded data."""
    
    # Load data
    data = load_routing_data()
    print(f"Loaded {len(data['locations'])} locations, {sum(data['demands'])} students")
    
    # Create routing model
    manager = pywrapcp.RoutingIndexManager(
        len(data['distance_matrix']),
        data['num_vehicles'],
        data['depot']
    )
    
    routing = pywrapcp.RoutingModel(manager)
    
    # Distance callback
    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data['distance_matrix'][from_node][to_node]
    
    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    # Add capacity constraint
    add_capacity_constraint(routing, data, manager)
    
    # Search parameters with time limit
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    search_parameters.time_limit.seconds = 30
    
    # Solve
    print("Solving...")
    solution = routing.SolveWithParameters(search_parameters)
    
    # Process solution
    return process_and_print_solution(data, manager, routing, solution)

if __name__ == "__main__":
    solve_bus_routing()
