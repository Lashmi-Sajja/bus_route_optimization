from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

def create_sample_data():
    """Create sample data for testing"""
    data = {}
    
    # Sample time matrix (6 locations: depot + 5 stops)
    data['time_matrix'] = [
        [0, 10, 15, 20, 25, 30],  # From depot
        [10, 0, 8, 12, 18, 22],   # From stop 1
        [15, 8, 0, 10, 15, 20],   # From stop 2
        [20, 12, 10, 0, 8, 15],   # From stop 3
        [25, 18, 15, 8, 0, 12],   # From stop 4
        [30, 22, 20, 15, 12, 0]   # From stop 5
    ]
    
    # Student demands at each location (depot has 0)
    data['demands'] = [0, 5, 8, 12, 6, 10]
    
    # Vehicle capacities
    data['vehicle_capacities'] = [20, 25]
    
    # Number of vehicles
    data['num_vehicles'] = 2
    
    # Depot location
    data['depot'] = 0
    
    return data

def solve_vrp():
    """Solve the Vehicle Routing Problem"""
    
    # Create data
    data = create_sample_data()
    
    # Create routing index manager
    manager = pywrapcp.RoutingIndexManager(
        len(data['time_matrix']),
        data['num_vehicles'],
        data['depot']
    )
    
    # Create routing model
    routing = pywrapcp.RoutingModel(manager)
    
    # Create time callback
    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data['time_matrix'][from_node][to_node]
    
    transit_callback_index = routing.RegisterTransitCallback(time_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    # Add capacity constraint
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return data['demands'][from_node]
    
    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,  # null capacity slack
        data['vehicle_capacities'],  # vehicle maximum capacities
        True,  # start cumul to zero
        'Capacity'
    )
    
    # Set search parameters
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )
    
    # Solve
    solution = routing.SolveWithParameters(search_parameters)
    
    # Print solution
    if solution:
        print_solution(data, manager, routing, solution)
    else:
        print('No solution found!')

def print_solution(data, manager, routing, solution):
    """Print the solution"""
    print('Solution found!')
    total_time = 0
    total_load = 0
    
    for vehicle_id in range(data['num_vehicles']):
        index = routing.Start(vehicle_id)
        route_time = 0
        route_load = 0
        route_str = f'Route for vehicle {vehicle_id}:\n'
        
        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            route_load += data['demands'][node_index]
            route_str += f' {node_index} (Load: {route_load}) -> '
            
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
        
        route_str += f' {manager.IndexToNode(index)}\n'
        route_str += f'Time: {route_time} min\n'
        route_str += f'Load: {route_load} students\n'
        
        print(route_str)
        total_time += route_time
        total_load += route_load
    
    print(f'Total time: {total_time} min')
    print(f'Total students: {total_load}')

if __name__ == '__main__':
    solve_vrp()
