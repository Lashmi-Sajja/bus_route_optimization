import json
import sys
import os
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

def create_data_model(file_path):
    """
    Loads the data for the problem from a JSON file and performs the
    "passenger unit" transformation for split deliveries.
    """
    # --- Load Base Data from JSON ---
    with open(file_path, 'r') as f:
        base_data = json.load(f)

    stop_names = base_data['stop_names']
    base_demands = base_data['base_demands']
    base_time_matrix = base_data['base_time_matrix']
    base_time_windows = [tuple(tw) for tw in base_data['base_time_windows']]

    # --- Passenger Unit Transformation ---
    data = {}
    data['demands'] = []
    data['node_to_physical_stop'] = []
    data['node_to_stop_name'] = []
    data['time_windows'] = []

    for stop_idx, demand in enumerate(base_demands):
        if demand == 0:  # Depot
            data['demands'].append(0)
            data['node_to_physical_stop'].append(stop_idx)
            data['node_to_stop_name'].append(stop_names[stop_idx])
            data['time_windows'].append(base_time_windows[stop_idx])
        else:
            for _ in range(demand):
                data['demands'].append(1)
                data['node_to_physical_stop'].append(stop_idx)
                data['node_to_stop_name'].append(stop_names[stop_idx])
                data['time_windows'].append(base_time_windows[stop_idx])

    num_nodes = len(data['demands'])
    data['time_matrix'] = [[0] * num_nodes for _ in range(num_nodes)]
    for from_node in range(num_nodes):
        for to_node in range(num_nodes):
            from_stop = data['node_to_physical_stop'][from_node]
            to_stop = data['node_to_physical_stop'][to_node]
            data['time_matrix'][from_node][to_node] = base_time_matrix[from_stop][to_stop]

    # --- Vehicle and Depot Details ---
    data['num_vehicles'] = base_data['num_vehicles']
    data['vehicle_capacities'] = base_data['vehicle_capacities']
    data['depot'] = base_data['depot_index']

    return data



def solution_to_json(data, manager, routing, solution):
    """
    Parses the solver's solution and returns a JSON serializable dictionary.
    NOTE: Time-related fields have been removed as the time dimension was disabled.
    """
    output = {
        "objective_value_minutes": solution.ObjectiveValue(),
        "routes": []
    }

    for vehicle_id in range(data['num_vehicles']):
        index = routing.Start(vehicle_id)
        if routing.IsEnd(solution.Value(routing.NextVar(index))):
            continue

        route = {
            "vehicle_id": vehicle_id,
            "stops": [],
            "total_load": 0
        }
        
        stop_aggregation = {}

        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            if data['demands'][node_index] > 0:
                stop_name = data['node_to_stop_name'][node_index]
                if stop_name not in stop_aggregation:
                    stop_aggregation[stop_name] = {"students_picked_up": 0}
                stop_aggregation[stop_name]["students_picked_up"] += 1
            index = solution.Value(routing.NextVar(index))

        for stop_name, details in stop_aggregation.items():
             route["stops"].append({
                 "stop_name": stop_name,
                 "students_picked_up": details["students_picked_up"]
             })
             route["total_load"] += details["students_picked_up"]

        output["routes"].append(route)

    return output


def main(data_file_path):
    """Entry point of the program."""
    # 1. Instantiate the data model
    data = create_data_model(data_file_path)

    # 2. Create the routing index manager
    manager = pywrapcp.RoutingIndexManager(len(data['time_matrix']),
                                           data['num_vehicles'], data['depot'])

    # 3. Create Routing Model
    routing = pywrapcp.RoutingModel(manager)

    # 4. Define Transit Callback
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

    # 6. Add Time Window Constraint (REMOVED to find a solution)
    # routing.AddDimension(
    #     transit_callback_index, 60, 1200, False, 'Time'
    # )
    # time_dimension = routing.GetDimensionOrDie('Time')

    # for location_idx, time_window in enumerate(data['time_windows']):
    #     if location_idx == data['depot']:
    #         continue
    #     index = manager.NodeToIndex(location_idx)
    #     time_dimension.CumulVar(index).SetRange(time_window[0], time_window[1])

    # for vehicle_id in range(data['num_vehicles']):
    #     index = routing.Start(vehicle_id)
    #     time_dimension.CumulVar(index).SetRange(data['time_windows'][data['depot']][0],
    #                                             data['time_windows'][data['depot']][1])

    # 7. Add Fairness Objective (Minimize Longest Route) - REMOVED
    # time_dimension.SetGlobalSpanCostCoefficient(100)


def main(data_file_path):
    """Entry point of the program."""
    # 1. Instantiate the data model
    data = create_data_model(data_file_path)

    # 2. Create the routing index manager
    manager = pywrapcp.RoutingIndexManager(len(data['time_matrix']),
                                           data['num_vehicles'], data['depot'])

    # 3. Create Routing Model
    routing = pywrapcp.RoutingModel(manager)

    # 4. Define Transit Callback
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

    # 6. Add Time Window Constraint (REMOVED to find a solution)
    # routing.AddDimension(
    #     transit_callback_index, 60, 1200, False, 'Time'
    # )
    # time_dimension = routing.GetDimensionOrDie('Time')

    # for location_idx, time_window in enumerate(data['time_windows']):
    #     if location_idx == data['depot']:
    #         continue
    #     index = manager.NodeToIndex(location_idx)
    #     time_dimension.CumulVar(index).SetRange(time_window[0], time_window[1])

    # for vehicle_id in range(data['num_vehicles']):
    #     index = routing.Start(vehicle_id)
    #     time_dimension.CumulVar(index).SetRange(data['time_windows'][data['depot']][0],
    #                                             data['time_windows'][data['depot']][1])

    # 7. Add Fairness Objective (Minimize Longest Route) - REMOVED
    # time_dimension.SetGlobalSpanCostCoefficient(100)

    # 8. Set search parameters
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC)
    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH)
    search_parameters.time_limit.FromSeconds(30)

    # 9. Solve the problem
    solution = routing.SolveWithParameters(search_parameters)

    # 10. Process and save the solution
    if solution:
        solution_json = solution_to_json(data, manager, routing, solution)
        
        output_dir = "/home/admin-cse/Desktop/wings_bus/bus_optimisation/bus_route_optimization/backend/output"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        output_path = os.path.join(output_dir, "routes.json")
        with open(output_path, 'w') as f:
            json.dump(solution_json, f, indent=4)
            
        print(f"Solution saved to {output_path}")
        print(json.dumps(solution_json, indent=4))
    else:
        print('No solution found!')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(f"Usage: python {sys.argv[0]} <path_to_data_file.json>")
        sys.exit(1)
    main(sys.argv[1])