# Copyright 2010-2024 Google LLC
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Capacitated Vehicle Routing Problem (CVRP)."""

import collections
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp


def create_data_model():
    """Stores the data for the problem."""
    data = {}
    data["stop_names"] = [
        "Terminus", "Himayat Nagar", "Punjagutta", "Ameerpet", "SR Nagar", 
        "Erragadda", "Bharat Nagar", "Moosapet", "Kphb", "jntu", "Nizampet"
    ]
    
    # Demands from clark.py
    data["demands"] = [0, 5, 6, 4, 2, 3, 1, 3, 2, 2, 2]
    data["bus_capacities"] = [13, 13, 13]
    data["num_vehicles"] = 3
    data["depot"] = 0

    # Create the time matrix using the same logic as clark.py
    num_stops = len(data["stop_names"])
    dist_matrix = collections.defaultdict(dict)
    
    # Initialize matrix
    for i in range(num_stops):
        for j in range(num_stops):
            from_node = data["stop_names"][i]
            to_node = data["stop_names"][j]
            if i == j:
                dist_matrix[from_node][to_node] = 0
            else:
                dist_matrix[from_node][to_node] = float('inf')

    connections = [
        ("Himayat Nagar", "Punjagutta", 20),
        ("Himayat Nagar", "Ameerpet", 30),
        ("Himayat Nagar", "SR Nagar", 35),
        ("Punjagutta", "Ameerpet", 10),
        ("Punjagutta", "SR Nagar", 15),
        ("Punjagutta", "Erragadda", 22),
        ("Ameerpet", "SR Nagar", 5),
        ("Ameerpet", "Erragadda", 12),
        ("Ameerpet", "Bharat Nagar", 14),
        ("SR Nagar", "Erragadda", 8),
        ("SR Nagar", "Bharat Nagar", 9),
        ("SR Nagar", "Moosapet", 10),
        ("SR Nagar", "Kphb", 13),
        ("Erragadda", "Bharat Nagar", 3),
        ("Erragadda", "Moosapet", 5),
        ("Erragadda", "Kphb", 25),
        ("Bharat Nagar", "Moosapet", 6),
        ("Bharat Nagar", "Kphb", 9),
        ("Bharat Nagar", "jntu", 10),
        ("Moosapet", "Kphb", 8),
        ("Moosapet", "jntu", 20),
        ("Moosapet", "Nizampet", 30),
        ("Kphb", "jntu", 10),
        ("Kphb", "Nizampet", 15),
        ("jntu", "Nizampet", 8),
        ("jntu", "Terminus", 15),
        ("Nizampet", "Terminus", 10),
    ]

    for stop1, stop2, dist in connections:
        dist_matrix[stop1][stop2] = dist
        dist_matrix[stop2][stop1] = dist

    # Floyd-Warshall algorithm to find all-pairs shortest paths
    nodes = data["stop_names"]
    for k in nodes:
        for i in nodes:
            for j in nodes:
                if dist_matrix[i][k] + dist_matrix[k][j] < dist_matrix[i][j]:
                    dist_matrix[i][j] = dist_matrix[i][k] + dist_matrix[k][j]
    
    # Convert the dict-based matrix to a list-based matrix for ortools
    time_matrix = []
    for from_node_name in nodes:
        row = [dist_matrix[from_node_name][to_node_name] for to_node_name in nodes]
        time_matrix.append(row)

    data["time_matrix"] = time_matrix
    return data

def print_solution(data, manager, routing, solution):
    """Prints solution on console."""
    print(f"Objective: {solution.ObjectiveValue()}")
    total_time = 0
    total_load = 0
    for vehicle_id in range(data["num_vehicles"]):
        index = routing.Start(vehicle_id)
        plan_output = f"Route for vehicle {vehicle_id}:\n"
        route_time = 0
        route_load = 0
        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            route_load += data["demands"][node_index]
            plan_output += f" {data['stop_names'][node_index]} ->"
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
        plan_output += f" {data['stop_names'][manager.IndexToNode(index)]}\n"
        plan_output += f"Time of the route: {route_time}min\n"
        plan_output += f"Load of the route: {route_load}\n"
        print(plan_output)
        total_time += route_time
        total_load += route_load
    print(f"Total time of all routes: {total_time}min")
    print(f"Total load of all routes: {total_load}")

def main():
    """Solve the CVRP problem."""
    # Instantiate the data problem.
    data = create_data_model()

    # Create the routing index manager.
    manager = pywrapcp.RoutingIndexManager(
        len(data["time_matrix"]),
        data["num_vehicles"],
        data["depot"]
    )

    # Create Routing Model.
    routing = pywrapcp.RoutingModel(manager)

    # Create and register a transit callback.
    def time_callback(from_index, to_index):
        """Returns the travel time between the two nodes."""
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data["time_matrix"][from_node][to_node]

    transit_callback_index = routing.RegisterTransitCallback(time_callback)

    # Define cost of each arc.
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    # Add Capacity constraint.
    def demand_callback(from_index):
        """Returns the demand of the node."""
        from_node = manager.IndexToNode(from_index)
        return data["demands"][from_node]

    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,  # null capacity slack
        data["bus_capacities"],
        True,  # start cumul to zero
        "Capacity"
    )

    # Setting first solution heuristic.
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )
    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    )
    search_parameters.time_limit.FromSeconds(1)

    # Solve the problem.
    solution = routing.SolveWithParameters(search_parameters)

    # Print solution on console.
    if solution:
        print_solution(data, manager, routing, solution)
    else:
        print("No solution found !")

if __name__ == "__main__":
    main()