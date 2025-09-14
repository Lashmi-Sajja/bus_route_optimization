"""
Main solver script for bus route optimization.
Integrates data loading, constraints, and solution processing.
"""

import logging
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

from data_loader import BusDataLoader
from modular_solver.constraints import add_capacity_constraint
from modular_solver.solution_processor import process_and_print_solution

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def create_routing_model(data):
    """Create OR-Tools routing model."""
    # Create the routing index manager
    manager = pywrapcp.RoutingIndexManager(
        len(data['distance_matrix']),
        data['num_vehicles'],
        data['depot']
    )
    
    # Create routing model
    routing = pywrapcp.RoutingModel(manager)
    
    # Create distance callback
    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return int(data['distance_matrix'][from_node][to_node] * 100)  # Scale for integer
    
    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    return manager, routing


def solve_bus_routing():
    """Main function to solve bus routing problem."""
    try:
        print("=== BUS ROUTE OPTIMIZATION ===\n")
        
        # Load data
        print("Loading data...")
        data_loader = BusDataLoader()
        data = data_loader.load_all_data()
        data_loader.print_data_summary()
        
        # Create routing model
        print("\nCreating routing model...")
        manager, routing = create_routing_model(data)
        
        # Add constraints
        print("Adding capacity constraints...")
        add_capacity_constraint(routing, data, manager)
        
        # Set search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        search_parameters.time_limit.seconds = 30
        
        # Solve the problem
        print("Solving routing problem...")
        solution = routing.SolveWithParameters(search_parameters)
        
        # Process and display solution
        if solution:
            print("\n=== SOLUTION FOUND ===")
            result = process_and_print_solution(data, manager, routing, solution)
            
            # Save solution to file
            if result['status'] == 'success':
                print(f"\nOptimization completed successfully!")
                print(f"Total vehicles used: {result['metrics']['total_vehicles_used']}")
                print(f"Total distance: {result['metrics']['total_distance']:.2f} km")
                print(f"Total students transported: {result['metrics']['total_students']}")
            
        else:
            print("No solution found!")
            
    except Exception as e:
        logger.error(f"Error in main solver: {str(e)}")
        raise


if __name__ == "__main__":
    solve_bus_routing()
