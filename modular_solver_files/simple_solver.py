"""
Simplified solver for testing with top student locations.
"""

import logging
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import pandas as pd

from modular_solver.constraints import add_capacity_constraint
from modular_solver.solution_processor import process_and_print_solution

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def create_simple_data():
    """Create simplified data with top 10 locations."""
    # Top locations with student counts (from the data)
    locations = [
        {'id': 0, 'name': 'DEPOT (School)', 'latitude': 17.4500, 'longitude': 78.4500},
        {'id': 1, 'name': 'V V NAGAR ARCH', 'latitude': 17.4600, 'longitude': 78.4600},
        {'id': 2, 'name': 'MOTI NAGAR', 'latitude': 17.4700, 'longitude': 78.4700},
        {'id': 3, 'name': 'KOMPALLY', 'latitude': 17.4800, 'longitude': 78.4800},
        {'id': 4, 'name': 'LINGAMPALLY', 'latitude': 17.4900, 'longitude': 78.4900},
        {'id': 5, 'name': 'GAJULARAMARAM', 'latitude': 17.5000, 'longitude': 78.5000},
        {'id': 6, 'name': 'MOOSAPET SIGNAL', 'latitude': 17.5100, 'longitude': 78.5100},
    ]
    
    # Demands (students at each location)
    demands = [0, 17, 12, 12, 11, 10, 10]  # Depot has 0 demand
    
    # Simple distance matrix (in km)
    distance_matrix = [
        [0, 5, 8, 12, 15, 18, 20],
        [5, 0, 6, 10, 13, 16, 18],
        [8, 6, 0, 7, 11, 14, 16],
        [12, 10, 7, 0, 8, 12, 15],
        [15, 13, 11, 8, 0, 9, 12],
        [18, 16, 14, 12, 9, 0, 8],
        [20, 18, 16, 15, 12, 8, 0]
    ]
    
    return {
        'locations': locations,
        'demands': demands,
        'distance_matrix': distance_matrix,
        'vehicle_capacities': [30, 30, 30],  # 3 buses with 30 capacity each
        'num_vehicles': 3,
        'depot': 0
    }


def create_routing_model(data):
    """Create OR-Tools routing model."""
    manager = pywrapcp.RoutingIndexManager(
        len(data['distance_matrix']),
        data['num_vehicles'],
        data['depot']
    )
    
    routing = pywrapcp.RoutingModel(manager)
    
    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return int(data['distance_matrix'][from_node][to_node] * 100)
    
    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    return manager, routing


def solve_simple_routing():
    """Solve simplified routing problem."""
    try:
        print("=== SIMPLIFIED BUS ROUTE OPTIMIZATION ===\n")
        
        # Create simple data
        data = create_simple_data()
        print(f"Locations: {len(data['locations'])}")
        print(f"Total students: {sum(data['demands'])}")
        print(f"Vehicles: {data['num_vehicles']} (capacity: {data['vehicle_capacities'][0]} each)")
        
        # Create routing model
        manager, routing = create_routing_model(data)
        
        # Add constraints
        add_capacity_constraint(routing, data, manager)
        
        # Set search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.time_limit.seconds = 10
        
        # Solve
        print("\nSolving...")
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            print("\n=== SOLUTION FOUND ===")
            result = process_and_print_solution(data, manager, routing, solution)
            
            if result['status'] == 'success':
                print(f"\nSUCCESS!")
                print(f"Vehicles used: {result['metrics']['total_vehicles_used']}")
                print(f"Total distance: {result['metrics']['total_distance']:.1f} km")
                print(f"Students transported: {result['metrics']['total_students']}")
        else:
            print("No solution found!")
            
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        raise


if __name__ == "__main__":
    solve_simple_routing()
