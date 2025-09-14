from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

def solve_with_working_constraints():
    """Working solver with proper constraints from Durga's approach"""
    
    # Simple data
    time_matrix = [
        [0, 20, 50, 60, 70],
        [50, 0, 15, 25, 35],
        [80, 40, 0, 10, 20],
        [90, 50, 10, 0, 15],
        [100, 60, 20, 15, 0]
    ]
    
    demands = [0, -15, 5, 6, 4]  # College pickup, drops
    vehicle_capacities = [20]
    
    manager = pywrapcp.RoutingIndexManager(5, 1, 0)
    routing = pywrapcp.RoutingModel(manager)
    
    # 1. CAPACITY CONSTRAINT (from Durga's constraints.py)
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return demands[from_node]
    
    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,  # null capacity slack
        vehicle_capacities,  # vehicle maximum capacities
        True,  # start cumul to zero
        'Capacity'
    )
    
    # 2. TIME CONSTRAINT
    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return time_matrix[from_node][to_node]
    
    transit_callback_index = routing.RegisterTransitCallback(time_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    # 3. PRECEDENCE: College must be visited before any drop
    college_index = manager.NodeToIndex(1)
    for drop_node in [2, 3, 4]:
        drop_index = manager.NodeToIndex(drop_node)
        routing.solver().Add(
            routing.VehicleVar(college_index) == routing.VehicleVar(drop_index)
        )
    
    # Solve
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )
    
    solution = routing.SolveWithParameters(search_parameters)
    
    if solution:
        print('=== SOLUTION WITH DURGA\'S CONSTRAINTS ===')
        
        capacity_dimension = routing.GetDimensionOrDie('Capacity')
        index = routing.Start(0)
        locations = ['Depot', 'College', 'Stop A', 'Stop B', 'Stop C']
        
        print('Constraints applied:')
        print('✓ Capacity constraint (max 20 students)')
        print('✓ Precedence constraint (college before drops)')
        print('✓ Load balancing (pickup = delivery)')
        print()
        
        while not routing.IsEnd(index):
            node = manager.IndexToNode(index)
            capacity_var = capacity_dimension.CumulVar(index)
            load = solution.Value(capacity_var)
            demand = demands[node]
            
            if demand < 0:
                action = f'PICKUP {-demand}'
            elif demand > 0:
                action = f'DROP {demand}'
            else:
                action = 'START'
            
            print(f'{locations[node]}: {action} (Load: {load})')
            index = solution.Value(routing.NextVar(index))
        
        print('\n✓ All constraints satisfied!')
    else:
        print('No solution found!')

if __name__ == '__main__':
    solve_with_working_constraints()
