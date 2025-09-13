"""
Simplified test solver to verify the integration works.
"""

import pandas as pd
import numpy as np
from ortools.constraint_solver import routing_enums_pb2, pywrapcp

def test_simple_routing():
    """Test with simplified data."""
    
    # Load actual data sizes
    locations_df = pd.read_csv("data/locations_with_coords.csv")
    students_df = pd.read_csv("data/student_data.csv")
    
    num_locations = min(10, len(locations_df))  # Limit to 10 for testing
    
    # Simple distance matrix (random for testing)
    np.random.seed(42)
    distance_matrix = np.random.randint(1, 100, (num_locations, num_locations))
    np.fill_diagonal(distance_matrix, 0)
    
    # Simple demands (first few locations get students)
    demands = [0] * num_locations
    demands[1] = 15  # Location 1 has 15 students
    demands[2] = 20  # Location 2 has 20 students
    demands[3] = 10  # Location 3 has 10 students
    
    # 2 buses with 30 capacity each
    num_vehicles = 2
    vehicle_capacities = [30, 30]
    
    print(f"Testing with {num_locations} locations, {sum(demands)} students, {num_vehicles} vehicles")
    
    # Create routing model
    manager = pywrapcp.RoutingIndexManager(num_locations, num_vehicles, 0)
    routing = pywrapcp.RoutingModel(manager)
    
    # Distance callback
    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return int(distance_matrix[from_node][to_node])
    
    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    # Capacity constraint
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return demands[from_node]
    
    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index, 0, vehicle_capacities, True, 'Capacity'
    )
    
    # Solve
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    search_parameters.time_limit.seconds = 10
    
    print("Solving...")
    solution = routing.SolveWithParameters(search_parameters)
    
    if solution:
        print("Solution found!")
        for vehicle_id in range(num_vehicles):
            index = routing.Start(vehicle_id)
            route = []
            total_load = 0
            
            while not routing.IsEnd(index):
                node = manager.IndexToNode(index)
                route.append(node)
                total_load += demands[node]
                index = solution.Value(routing.NextVar(index))
            
            route.append(manager.IndexToNode(index))
            print(f"Vehicle {vehicle_id}: {' -> '.join(map(str, route))}, Load: {total_load}")
    else:
        print("No solution found")

if __name__ == "__main__":
    test_simple_routing()
