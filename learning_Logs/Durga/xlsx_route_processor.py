
import pandas as pd
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import os

def create_data_from_xlsx(xlsx_path):
    """
    Loads and processes data from an XLSX file to create a data model for the VRP.

    ASSUMPTIONS:
    1. The XLSX file has three columns: 'Stop Name', 'Students', and 'Time from Previous (min)'.
    2. The first row represents the first stop after the depot.
    3. Travel times are sequential. A full time matrix is estimated based on this sequence.
       This is a major simplification and may not reflect real-world travel times.
    """
    print(f"Loading data from: {xlsx_path}")
    
    # --- 1. Load data using pandas ---
    try:
        df = pd.read_excel(xlsx_path)
    except FileNotFoundError:
        print(f"Error: File not found at {xlsx_path}")
        return None

    # --- 2. Define static vehicle and depot information ---
    # These are assumed for this example.
    data = {}
    data['num_vehicles'] = 2
    data['vehicle_capacities'] = [60, 60] # Assuming two buses with capacity 60
    
    # --- 3. Prepare stop names, demands, and sequential times ---
    # Add a depot at the beginning
    stop_names = ['Depot'] + df['Stop Name'].tolist()
    demands = [0] + df['Students'].tolist()
    # Time from previous stop. Depot to first stop is assumed to be 10 mins.
    sequential_times = [0, 10] + df['Time from Previous (min)'].tolist()

    num_locations = len(stop_names)
    data['depot'] = 0
    data['demands'] = demands
    data['stop_names'] = stop_names

    # --- 4. Build the estimated time matrix ---
    # This is a simplified estimation.
    # time_matrix[i][j] = travel time from stop i to stop j.
    time_matrix = [[0] * num_locations for _ in range(num_locations)]
    
    # First, calculate cumulative time from the depot along the main route
    cumulative_time = [0] * num_locations
    for i in range(1, num_locations):
        cumulative_time[i] = cumulative_time[i-1] + sequential_times[i]

    # Estimate pairwise travel time
    for i in range(num_locations):
        for j in range(num_locations):
            if i == j:
                continue
            # Time is the absolute difference in cumulative time from depot
            time_matrix[i][j] = abs(cumulative_time[j] - cumulative_time[i])

    data['time_matrix'] = time_matrix
    
    print("Data model created successfully.")
    return data

def print_solution(data, manager, routing, solution):
    """Prints solution to console."""
    print(f'Objective: {solution.ObjectiveValue()} minutes')
    max_route_time = 0
    for vehicle_id in range(data['num_vehicles']):
        index = routing.Start(vehicle_id)
        if routing.IsEnd(solution.Value(routing.NextVar(index))):
            continue
        plan_output = f'Route for vehicle {vehicle_id}:\n'
        route_load = 0
        route_time = 0
        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            route_load += data['demands'][node_index]
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            plan_output += f" {data['stop_names'][node_index]} (Load:{route_load}) ->"
        
        plan_output += f' {data["stop_names"][manager.IndexToNode(index)]}\n'
        plan_output += f'Time of the route: {route_time}min\n'
        plan_output += f'Load of the route: {route_load}\n'
        print(plan_output)
        max_route_time = max(route_time, max_route_time)
    print(f'Maximum of the route times: {max_route_time}min')


def main(xlsx_path):
    """Solve the VRP problem."""
    # 1. Create data model from XLSX
    data = create_data_from_xlsx(xlsx_path)
    if data is None:
        return

    # 2. Create the routing index manager
    manager = pywrapcp.RoutingIndexManager(len(data['time_matrix']),
                                           data['num_vehicles'], data['depot'])

    # 3. Create Routing Model
    routing = pywrapcp.RoutingModel(manager)

    # 4. Create and register a transit callback
    def time_callback(from_index, to_index):
        """Returns the travel time between the two nodes."""
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data['time_matrix'][from_node][to_node]

    transit_callback_index = routing.RegisterTransitCallback(time_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    # 5. Add Capacity constraint
    def demand_callback(from_index):
        """Returns the demand of the node."""
        from_node = manager.IndexToNode(from_index)
        return data['demands'][from_node]

    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,  # no slack
        data['vehicle_capacities'],  # vehicle capacities
        True,  # start cumul to zero
        'Capacity')

    # 6. Setting search parameters
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC)
    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH)
    search_parameters.time_limit.FromSeconds(30)

    # 7. Solve the problem
    print("Solving...")
    solution = routing.SolveWithParameters(search_parameters)

    # 8. Print solution on console
    if solution:
        print("Solution found!")
        print_solution(data, manager, routing, solution)
    else:
        print('No solution found!')


if __name__ == '__main__':
    # Construct the absolute path to the XLSX file
    # This makes the script runnable from any directory
    # Note: This relative path logic works when the script is executed from its own directory.
    # For simplicity, we are providing a direct absolute path.
    xlsx_file_path = '/home/admin-cse/Desktop/wings_bus/bus_optimisation/Datasets/Route_10.xlsx'
    
    if os.path.exists(xlsx_file_path):
        main(xlsx_file_path)
    else:
        print(f"Error: XLSX file not found at {xlsx_file_path}")
        print("Please ensure the file exists or modify the path in the script.")
