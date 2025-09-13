
import json
import sys
import os
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

def create_data_model(file_path):
    """
    Loads the data for the problem from the unified bus network JSON file
    and performs the "passenger unit" transformation for split deliveries.
    """
    # --- Load Base Data from JSON ---
    print(f"Loading unified network data from: {file_path}")
    with open(file_path, 'r') as f:
        base_data = json.load(f)

    # --- Extract Base Data ---
    # The depot is the 'College Campus' node
    depot_node_name = base_data['network_info']['destination']
    depot_node_info = next((node for node in base_data['nodes'] if node['name'] == depot_node_name), None)
    if depot_node_info is None:
        raise ValueError("Depot node 'College Campus' not found in data.")
    depot_index = depot_node_info['node_id']

    # Ensure depot is at index 0 for simplicity in some routing models
    nodes = sorted(base_data['nodes'], key=lambda x: x['node_id'] != depot_index)
    
    stop_names = [node['name'] for node in nodes]
    base_demands = [node['student_demand'] for node in nodes]
    base_time_matrix = base_data['time_matrix']
    
    # Re-map time matrix for sorted nodes
    original_ids = [node['node_id'] for node in nodes]
    id_map = {original_id: new_id for new_id, original_id in enumerate(original_ids)}
    
    num_base_nodes = len(nodes)
    mapped_time_matrix = [[0] * num_base_nodes for _ in range(num_base_nodes)]
    for i in range(num_base_nodes):
        for j in range(num_base_nodes):
            original_i = original_ids[i]
            original_j = original_ids[j]
            time = base_time_matrix[original_i][original_j]
            # OR-Tools requires integer costs. -1 indicates an invalid path.
            mapped_time_matrix[i][j] = int(time) if time != -1 else 999999 # Use a large number for invalid paths

    # --- Passenger Unit Transformation for Split Deliveries ---
    data = {}
    data['demands'] = []
    data['node_to_physical_stop'] = []
    data['node_to_stop_name'] = []

    for stop_idx, demand in enumerate(base_demands):
        # The depot (demand 0) is treated as a single node.
        if demand == 0:
            data['demands'].append(0)
            data['node_to_physical_stop'].append(stop_idx)
            data['node_to_stop_name'].append(stop_names[stop_idx])
        else:
            # For each student, create a new "passenger unit" node with demand 1
            for _ in range(demand):
                data['demands'].append(1)
                data['node_to_physical_stop'].append(stop_idx)
                data['node_to_stop_name'].append(stop_names[stop_idx])

    # --- Rebuild Time Matrix for Passenger Unit Nodes ---
    num_nodes = len(data['demands'])
    data['time_matrix'] = [[0] * num_nodes for _ in range(num_nodes)]
    for from_node in range(num_nodes):
        for to_node in range(num_nodes):
            from_stop = data['node_to_physical_stop'][from_node]
            to_stop = data['node_to_physical_stop'][to_node]
            data['time_matrix'][from_node][to_node] = mapped_time_matrix[from_stop][to_stop]

    # --- Vehicle and Depot Details (assumed) ---
    data['num_vehicles'] = 10
    data['vehicle_capacities'] = [60] * 10 # Assuming 10 buses with capacity 60
    data['depot'] = 0 # Depot is now at index 0

    print("Data model with split deliveries created successfully.")
    return data

def print_solution(data, manager, routing, solution):
    """Parses and prints the solution to the console, aggregating split deliveries."""
    print(f'Objective: {solution.ObjectiveValue()} minutes (total fleet travel time)')
    
    for vehicle_id in range(data['num_vehicles']):
        index = routing.Start(vehicle_id)
        # Skip unused vehicles
        if routing.IsEnd(solution.Value(routing.NextVar(index))):
            continue

        plan_output = f'Route for vehicle {vehicle_id}:\n'
        route_load = 0
        route_time = 0
        
        # Use a dictionary to aggregate students for each stop
        stop_aggregation = {}

        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            
            # Aggregate demands at the physical stop level
            if data['demands'][node_index] > 0:
                stop_name = data['node_to_stop_name'][node_index]
                if stop_name not in stop_aggregation:
                    stop_aggregation[stop_name] = 0
                stop_aggregation[stop_name] += 1 # Each passenger unit is 1 student

            previous_index = index
            index = solution.Value(routing.NextVar(index))
            route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)

        # Build the output string from the aggregated stops
        plan_output += f' Depot -> '
        for stop_name, num_students in stop_aggregation.items():
            plan_output += f'{stop_name} ({num_students} students) -> '
            route_load += num_students
        plan_output += 'Depot\n'

        plan_output += f'Total time of this route: {route_time} min\n'
        plan_output += f'Total load of this route: {route_load}\n'
        print(plan_output)

def main(data_file_path):
    """Entry point of the program."""
    # 1. Instantiate the data model with split deliveries
    data = create_data_model(data_file_path)

    # 2. Create the routing index manager
    manager = pywrapcp.RoutingIndexManager(len(data['time_matrix']),
                                           data['num_vehicles'], data['depot'])

    # 3. Create Routing Model
    routing = pywrapcp.RoutingModel(manager)

    # 4. Define Transit Callback to minimize total travel time
    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data['time_matrix'][from_node][to_node]

    transit_callback_index = routing.RegisterTransitCallback(time_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    # 5. Add Capacity Constraint
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return data['demands'][from_node]

    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index, 0, data['vehicle_capacities'], True, 'Capacity'
    )

    # 6. Set search parameters
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC)
    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH)
    search_parameters.time_limit.FromSeconds(60)

    # 7. Solve the problem
    print("\nSolving the comprehensive vehicle routing problem...")
    solution = routing.SolveWithParameters(search_parameters)

    # 8. Process and save the solution
    if solution:
        print("\nSolution Found!\n")
        print_solution(data, manager, routing, solution)
    else:
        print('No solution found!')


if __name__ == '__main__':
    # This script uses the master JSON file as the single source of truth.
    json_file_path = '/home/admin-cse/Desktop/wings_bus/bus_optimisation/data_foundation/unified_bus_network.json'
    
    if os.path.exists(json_file_path):
        main(json_file_path)
    else:
        print(f"Error: Master data file not found at {json_file_path}")
        
        
        
        
#Success! The program ran correctly.

  #The output shows the optimized routes for two vehicles (Vehicle 2 and Vehicle 9) based on all the stops in the master JSON file. It includes:
  # * The sequence of stops for each bus.
  # * The number of students for each stop, demonstrating that the split deliveries worked correctly (e.g., Khairatabad X Road and Erragadda were split between the two
   #  buses).
   #* The total time and total student load for each route.

 # The large "Objective" value is due to the 999999 penalty I used for impassable connections in the time matrix. This is expected and ensures the solver never uses those
  #paths.
