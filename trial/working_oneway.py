from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

def solve_oneway_bus():
    """Working one-way bus route solver"""
    
    # Simple data: depot -> college -> 3 stops
    time_matrix = [
        [0, 20, 50, 60, 70],    # From depot
        [50, 0, 15, 25, 35],    # From college  
        [80, 40, 0, 10, 20],    # From stop 1
        [90, 50, 10, 0, 15],    # From stop 2
        [100, 60, 20, 15, 0]    # From stop 3
    ]
    
    demands = [0, -15, 5, 6, 4]  # College pickup 15, drops total 15
    num_locations = 5
    num_vehicles = 1
    depot = 0
    
    # Create manager and model
    manager = pywrapcp.RoutingIndexManager(num_locations, num_vehicles, depot)
    routing = pywrapcp.RoutingModel(manager)
    
    # Distance callback
    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return time_matrix[from_node][to_node]
    
    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    # Capacity constraint
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return demands[from_node]
    
    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,  # null capacity slack
        [20],  # vehicle maximum capacity
        True,  # start cumul to zero
        'Capacity'
    )
    
    # Solve
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )
    search_parameters.time_limit.seconds = 30
    
    solution = routing.SolveWithParameters(search_parameters)
    
    # Print solution
    if solution:
        print('=== ONE-WAY BUS ROUTE SOLUTION ===')
        
        index = routing.Start(0)
        total_time = 0
        load = 0
        
        locations = ['Bus Depot', 'College', 'Stop A', 'Stop B', 'Stop C']
        
        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            load += demands[node_index]
            
            if demands[node_index] < 0:
                action = f'PICKUP {-demands[node_index]} students'
            elif demands[node_index] > 0:
                action = f'DROP {demands[node_index]} students'
            else:
                action = 'START'
            
            print(f'{locations[node_index]}: {action} (Current load: {load})')
            
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            
            if not routing.IsEnd(index):
                total_time += routing.GetArcCostForVehicle(previous_index, index, 0)
        
        print(f'\nTotal travel time: {total_time} minutes')
        print(f'Route completed successfully!')
        
    else:
        print('No solution found!')

if __name__ == '__main__':
    solve_oneway_bus()
