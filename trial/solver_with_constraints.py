from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
from constraints import add_capacity_constraint, add_time_windows, add_precedence_constraint

def create_constrained_data():
    """Create data with multiple constraints like Durga's approach"""
    
    data = {}
    
    # Time matrix: depot -> college -> drops
    data['time_matrix'] = [
        [0, 20, 50, 60, 70],    # From depot
        [50, 0, 15, 25, 35],    # From college  
        [80, 40, 0, 10, 20],    # From stop 1
        [90, 50, 10, 0, 15],    # From stop 2
        [100, 60, 20, 15, 0]    # From stop 3
    ]
    
    # Demands: college pickup, stops delivery
    data['demands'] = [0, -15, 5, 6, 4]
    
    # Time windows (start_time, end_time) in minutes
    data['time_windows'] = [
        (0, 300),    # Depot: anytime
        (60, 120),   # College: 1-2 hours
        (120, 180),  # Stop 1: 2-3 hours  
        (150, 210),  # Stop 2: 2.5-3.5 hours
        (180, 240)   # Stop 3: 3-4 hours
    ]
    
    data['vehicle_capacities'] = [20]
    data['num_vehicles'] = 1
    data['depot'] = 0
    
    return data

def solve_with_constraints():
    """Solve using Durga's constraint approach"""
    
    data = create_constrained_data()
    
    # Create manager and model
    manager = pywrapcp.RoutingIndexManager(
        len(data['time_matrix']),
        data['num_vehicles'],
        data['depot']
    )
    
    routing = pywrapcp.RoutingModel(manager)
    
    # Add constraints using Durga's modular approach
    print("Adding capacity constraint...")
    add_capacity_constraint(routing, data, manager)
    
    print("Adding time windows...")
    add_time_windows(routing, data, manager)
    
    print("Adding precedence constraint...")
    add_precedence_constraint(routing, manager, 1, [2, 3, 4])  # College before drops
    
    # Set objective (minimize time)
    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data['time_matrix'][from_node][to_node]
    
    transit_callback_index = routing.RegisterTransitCallback(time_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    # Solve
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )
    search_parameters.time_limit.seconds = 30
    
    solution = routing.SolveWithParameters(search_parameters)
    
    if solution:
        print_constrained_solution(data, manager, routing, solution)
    else:
        print('No solution found with constraints!')

def print_constrained_solution(data, manager, routing, solution):
    """Print solution with constraint details"""
    
    print('\n=== CONSTRAINED ONE-WAY SOLUTION ===')
    
    time_dimension = routing.GetDimensionOrDie('Time')
    capacity_dimension = routing.GetDimensionOrDie('Capacity')
    
    index = routing.Start(0)
    locations = ['Bus Depot', 'College', 'Stop A', 'Stop B', 'Stop C']
    
    while not routing.IsEnd(index):
        node = manager.IndexToNode(index)
        time_var = time_dimension.CumulVar(index)
        capacity_var = capacity_dimension.CumulVar(index)
        
        demand = data['demands'][node]
        time_window = data['time_windows'][node]
        
        print(f'{locations[node]}:')
        print(f'  Time: {solution.Value(time_var)} (window: {time_window})')
        print(f'  Load: {solution.Value(capacity_var)} students')
        
        if demand < 0:
            print(f'  Action: PICKUP {-demand} students')
        elif demand > 0:
            print(f'  Action: DROP {demand} students')
        else:
            print(f'  Action: START')
        
        index = solution.Value(routing.NextVar(index))
        print()
    
    print('All constraints satisfied!')

if __name__ == '__main__':
    solve_with_constraints()
