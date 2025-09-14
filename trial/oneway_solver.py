from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

def create_oneway_data():
    """Sample data for one-way trip: depot -> college -> student stops"""
    data = {}
    
    # Locations: 0=depot, 1=college, 2-5=student drop points
    data['time_matrix'] = [
        [0, 20, 999, 999, 999, 999],  # From depot (only to college)
        [999, 0, 15, 18, 22, 25],     # From college (to all stops)
        [999, 999, 0, 8, 12, 18],     # Between student stops
        [999, 999, 8, 0, 6, 10],
        [999, 999, 12, 6, 0, 8],
        [999, 999, 18, 10, 8, 0]
    ]
    
    # Demands: college=-30 (pickup), stops=positive (dropoff)
    data['demands'] = [0, -30, 8, 12, 6, 4]  # Total pickup = total dropoff
    
    data['vehicle_capacities'] = [30]
    data['num_vehicles'] = 1
    data['depot'] = 0
    
    return data

def solve_oneway_vrp():
    """Solve one-way VRP (no return to depot)"""
    
    data = create_oneway_data()
    
    # Create manager - different start and end points
    manager = pywrapcp.RoutingIndexManager(
        len(data['time_matrix']),
        data['num_vehicles'],
        [data['depot']],  # Start at depot
        [len(data['time_matrix'])-1]  # End at last stop (no return)
    )
    
    routing = pywrapcp.RoutingModel(manager)
    
    # Time callback
    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data['time_matrix'][from_node][to_node]
    
    transit_callback_index = routing.RegisterTransitCallback(time_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    # Capacity constraint (pickup/delivery)
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return data['demands'][from_node]
    
    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,
        data['vehicle_capacities'],
        True,
        'Capacity'
    )
    
    # Force visit college first (after depot)
    college_index = manager.NodeToIndex(1)  # College is node 1
    routing.AddDisjunction([college_index], 0)  # Must visit
    
    # Solve
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )
    
    solution = routing.SolveWithParameters(search_parameters)
    
    if solution:
        print_oneway_solution(data, manager, routing, solution)
    else:
        print('No solution found!')

def print_oneway_solution(data, manager, routing, solution):
    """Print one-way solution"""
    print('One-way trip solution:')
    
    vehicle_id = 0
    index = routing.Start(vehicle_id)
    route_time = 0
    route_load = 0
    route_str = 'Route: '
    
    locations = ['Depot', 'College', 'Stop A', 'Stop B', 'Stop C', 'Stop D']
    
    while not routing.IsEnd(index):
        node_index = manager.IndexToNode(index)
        demand = data['demands'][node_index]
        route_load += demand
        
        if demand < 0:
            route_str += f'{locations[node_index]} (Pickup {-demand}) -> '
        elif demand > 0:
            route_str += f'{locations[node_index]} (Drop {demand}) -> '
        else:
            route_str += f'{locations[node_index]} -> '
        
        previous_index = index
        index = solution.Value(routing.NextVar(index))
        if not routing.IsEnd(index):
            route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
    
    # Final stop
    final_node = manager.IndexToNode(index)
    route_str += f'{locations[final_node]} (END)'
    
    print(route_str)
    print(f'Total time: {route_time} minutes')
    print(f'Final load: {route_load} (should be 0)')

if __name__ == '__main__':
    solve_oneway_vrp()
