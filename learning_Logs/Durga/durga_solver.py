
import json
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import os

def create_data_model():
    """
    Creates the data for the problem, including the "passenger unit" transformation
    for split deliveries.
    """
    # --- Base Data ---
    # Stop names for clarity in the final output
    stop_names = ["Depot", "Stop A", "Stop B", "Stop C", "Stop D"]
    
    # Demands: Number of students to pick up at each stop. Depot is 0.
    base_demands = [0, 15, 12, 8, 20]

    # Time Matrix: Travel time between physical locations (in minutes).
    base_time_matrix = [
        [0, 10, 15, 20, 12],
        [10, 0, 8, 18, 20],
        [15, 8, 0, 5, 25],
        [20, 18, 5, 0, 10],
        [12, 20, 25, 10, 0],
    ]

    # Time Windows: Allowed pickup time window for each stop (in minutes from start).
    base_time_windows = [
        (0, 1000), # Depot
        (480, 495),  # Stop A: 8:00 - 8:15
        (490, 505),  # Stop B: 8:10 - 8:25
        (485, 500),  # Stop C: 8:05 - 8:20
        (500, 515),  # Stop D: 8:20 - 8:35
    ]

    # --- Passenger Unit Transformation ---
    # This is the core of enabling split deliveries.
    # We transform a stop with N students into N individual "passenger nodes"
    # at the same physical location, each with a demand of 1.

    data = {}
    data['demands'] = []
    data['node_to_physical_stop'] = [] # Maps each new node back to its original stop index
    data['node_to_stop_name'] = [] # Maps each new node to its original stop name
    data['time_windows'] = []

    # Create nodes for each passenger
    for stop_idx, demand in enumerate(base_demands):
        if demand == 0: # Depot
            data['demands'].append(0)
            data['node_to_physical_stop'].append(stop_idx)
            data['node_to_stop_name'].append(stop_names[stop_idx])
            data['time_windows'].append(base_time_windows[stop_idx])
        else:
            for _ in range(demand):
                data['demands'].append(1) # Each passenger has a demand of 1
                data['node_to_physical_stop'].append(stop_idx)
                data['node_to_stop_name'].append(stop_names[stop_idx])
                data['time_windows'].append(base_time_windows[stop_idx])

    # Create the expanded time matrix
    num_nodes = len(data['demands'])
    data['time_matrix'] = [[0] * num_nodes for _ in range(num_nodes)]
    for from_node in range(num_nodes):
        for to_node in range(num_nodes):
            from_stop = data['node_to_physical_stop'][from_node]
            to_stop = data['node_to_physical_stop'][to_node]
            data['time_matrix'][from_node][to_node] = base_time_matrix[from_stop][to_stop]

    # --- Vehicle and Depot Details ---
    data['num_vehicles'] = 2
    data['vehicle_capacities'] = [25, 30] # Bus 1: 25, Bus 2: 30
    data['depot'] = 0 # The depot is the first node in our transformed model

    return data


def solution_to_json(data, manager, routing, solution):
    """
    Parses the solver's solution and returns a JSON serializable dictionary.
    This function reverses the "passenger unit" transformation for a clean output.
    """
    output = {
        "objective_value": solution.ObjectiveValue(),
        "total_travel_time": 0,
        "routes": []
    }
    time_dimension = routing.GetDimensionOrDie('Time')

    for vehicle_id in range(data['num_vehicles']):
        index = routing.Start(vehicle_id)
        
        # Skip unused vehicles
        if routing.IsEnd(solution.Value(routing.NextVar(index))):
            continue

        route = {
            "vehicle_id": vehicle_id,
            "stops": [],
            "total_load": 0,
            "total_time": 0
        }
        
        # Store stop-level aggregations
        stop_aggregation = {} # {stop_name: {students: count, arrival_time: time}}

        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            
            # Only process passenger nodes (demand > 0)
            if data['demands'][node_index] > 0:
                stop_name = data['node_to_stop_name'][node_index]
                time_var = time_dimension.CumulVar(index)
                arrival_time = solution.Min(time_var)

                if stop_name not in stop_aggregation:
                    stop_aggregation[stop_name] = {"students_picked_up": 0, "arrival_time": arrival_time}
                
                stop_aggregation[stop_name]["students_picked_up"] += 1

            index = solution.Value(routing.NextVar(index))

        # Convert aggregated stops to a list
        for stop_name, details in sorted(stop_aggregation.items(), key=lambda item: item[1]['arrival_time']):
             route["stops"].append({
                 "stop_name": stop_name,
                 "students_picked_up": details["students_picked_up"],
                 "arrival_time_minutes": details["arrival_time"]
             })
             route["total_load"] += details["students_picked_up"]

        # Add final route metrics
        route_end_time = solution.Min(time_dimension.CumulVar(index))
        route["total_time"] = route_end_time
        output["total_travel_time"] += route_end_time
        output["routes"].append(route)

    return output


def main():
    """Entry point of the program."""
    # 1. Instantiate the data model
    data = create_data_model()

    # 2. Create the routing index manager
    manager = pywrapcp.RoutingIndexManager(len(data['time_matrix']),
                                           data['num_vehicles'], data['depot'])

    # 3. Create Routing Model
    routing = pywrapcp.RoutingModel(manager)

    # --- DEFINE CONSTRAINTS AND OBJECTIVES ---

    # 4. Define Transit Callback (Primary Objective)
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
        demand_callback_index,
        0,  # No slack
        data['vehicle_capacities'],
        True,  # Start cumul to zero
        'Capacity')

    # 6. Add Time Window Constraint
    routing.AddDimension(
        transit_callback_index,
        60,    # Allow up to 60 minutes waiting time
        1200,  # Maximum total time for any vehicle route
        False, # Don't force start cumul to zero
        'Time')
    time_dimension = routing.GetDimensionOrDie('Time')

    for location_idx, time_window in enumerate(data['time_windows']):
        if location_idx == data['depot']:
            continue
        index = manager.NodeToIndex(location_idx)
        time_dimension.CumulVar(index).SetRange(time_window[0], time_window[1])

    for vehicle_id in range(data['num_vehicles']):
        index = routing.Start(vehicle_id)
        time_dimension.CumulVar(index).SetRange(data['time_windows'][data['depot']][0],
                                                data['time_windows'][data['depot']][1])

    # 7. Add Fairness Objective (Minimize Longest Route)
    time_dimension.SetGlobalSpanCostCoefficient(100)

    # 8. Set search parameters
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC)
    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH)
    search_parameters.time_limit.FromSeconds(5)

    # 9. Solve the problem
    solution = routing.SolveWithParameters(search_parameters)

    # 10. Process and save the solution
    if solution:
        solution_json = solution_to_json(data, manager, routing, solution)
        
        # Ensure output directory exists
        output_dir = "/home/admin-cse/Desktop/wings_bus/bus_optimisation/bus_route_optimization/backend/output"
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        output_path = os.path.join(output_dir, "routes.json")
        with open(output_path, 'w') as f:
            json.dump(solution_json, f, indent=4)
            
        print(f"Solution saved to {output_path}")
        # For verification, print the JSON to console as well
        # print(json.dumps(solution_json, indent=4))

    else:
        print('No solution found!')


if __name__ == '__main__':
    main()
