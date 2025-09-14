from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

def create_simple_oneway():
    """Simple one-way: depot -> college -> drops -> end"""
    data = {}
    
    # 0=depot, 1=college, 2-4=drop points
    data['time_matrix'] = [
        [0, 20, 999, 999, 999],  # Depot only to college
        [999, 0, 15, 18, 22],    # College to drops
        [999, 999, 0, 8, 12],    # Between drops
        [999, 999, 8, 0, 6],
        [999, 999, 12, 6, 0]
    ]
    
    # College has negative demand (pickup), drops have positive (delivery)
    data['demands'] = [0, -20, 8, 7, 5]  # Pickup 20, drop 8+7+5=20
    
    data['vehicle_capacities'] = [25]
    data['num_vehicles'] = 1
    data['depot'] = 0
    
    return data

def solve_simple_oneway():
    """Solve with forced sequence: depot -> college -> drops"""
    
    data = create_simple_oneway()
    
    manager = pywrapcp.RoutingIndexManager(
        len(data['time_matrix']),
        data['num_vehicles'], 
        data['depot']
    )
    
    routing = pywrapcp.RoutingModel(manager)
    
    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data['time_matrix'][from_node][to_node]
    
    transit_callback_index = routing.RegisterTransitCallback(time_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    # Capacity constraint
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
    
    # Force college as first stop after depot
    college_index = manager.NodeToIndex(1)
    depot_index = routing.Start(0)
    routing.solver().Add(routing.NextVar(depot_index) == college_index)
    
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )
    
    solution = routing.SolveWithParameters(search_parameters)
    
    if solution:
        print_simple_solution(data, manager, routing, solution)
    else:
        print('No solution found!')

def print_simple_solution(data, manager, routing, solution):
    """Print the one-way solution"""
    print('=== ONE-WAY BUS ROUTE ===')
    
    index = routing.Start(0)
    route_time = 0
    current_load = 0
    step = 1
    
    locations = ['Bus Depot', 'College Campus', 'Stop A', 'Stop B', 'Stop C']
    
    while not routing.IsEnd(index):
        node = manager.IndexToNode(index)
        demand = data['demands'][node]
        current_load += demand
        
        if demand < 0:
            print(f'{step}. {locations[node]} - PICKUP {-demand} students (Load: {current_load})')
        elif demand > 0:
            print(f'{step}. {locations[node]} - DROP {demand} students (Load: {current_load})')
        else:
            print(f'{step}. {locations[node]} - START (Load: {current_load})')
        
        previous_index = index
        index = solution.Value(routing.NextVar(index))
        
        if not routing.IsEnd(index):
            route_time += routing.GetArcCostForVehicle(previous_index, index, 0)
        
        step += 1
    
    print(f'\nTotal time: {route_time} minutes')
    print(f'Final load: {current_load} (should be 0)')

if __name__ == '__main__':
    solve_simple_oneway()
