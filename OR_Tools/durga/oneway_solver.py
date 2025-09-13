"""
One-way bus routing solver with time display.
"""

import pandas as pd
import numpy as np
from ortools.constraint_solver import routing_enums_pb2, pywrapcp

def solve_oneway_routing():
    """Solve one-way routing (school to pickup points)."""
    
    # Load data
    locations_df = pd.read_csv("data/locations_with_coords.csv")
    edges_df = pd.read_csv("data/filtered_edge_costs.csv")
    
    num_locations = min(10, len(locations_df))
    
    # Create matrices from edge data
    distance_matrix = np.full((num_locations, num_locations), 999, dtype=int)
    time_matrix = np.full((num_locations, num_locations), 999, dtype=int)
    np.fill_diagonal(distance_matrix, 0)
    np.fill_diagonal(time_matrix, 0)
    
    # Fill from actual data
    for _, row in edges_df.iterrows():
        from_id = int(row['node1_id']) - 1
        to_id = int(row['node2_id']) - 1
        
        if 0 <= from_id < num_locations and 0 <= to_id < num_locations:
            distance_matrix[from_id][to_id] = int(row['distance_km'] * 1000)
            distance_matrix[to_id][from_id] = int(row['distance_km'] * 1000)
            time_matrix[from_id][to_id] = int(row['travel_time_minutes'])
            time_matrix[to_id][from_id] = int(row['travel_time_minutes'])
    
    # Student pickup demands
    demands = [0] * num_locations
    demands[1] = 15
    demands[2] = 20  
    demands[3] = 10
    
    num_vehicles = 2
    vehicle_capacities = [30, 30]
    
    print("=== ONE-WAY BUS ROUTING ===")
    print(f"School (0) → Pickup points")
    print(f"Locations: {num_locations}, Students: {sum(demands)}, Buses: {num_vehicles}\n")
    
    # One-way routing: start at school, end at last pickup
    manager = pywrapcp.RoutingIndexManager(num_locations, num_vehicles, 0)
    routing = pywrapcp.RoutingModel(manager)
    
    # Distance callback
    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return distance_matrix[from_node][to_node]
    
    # Time callback  
    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return time_matrix[from_node][to_node]
    
    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    time_callback_index = routing.RegisterTransitCallback(time_callback)
    
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    # Add time dimension
    routing.AddDimension(time_callback_index, 0, 120, True, 'Time')
    
    # Capacity constraint
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return demands[from_node]
    
    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index, 0, vehicle_capacities, True, 'Capacity'
    )
    
    # Solve
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    search_parameters.time_limit.seconds = 10
    
    solution = routing.SolveWithParameters(search_parameters)
    
    if solution:
        time_dimension = routing.GetDimensionOrDie('Time')
        
        for vehicle_id in range(num_vehicles):
            index = routing.Start(vehicle_id)
            route = []
            total_students = 0
            
            print(f"Bus {vehicle_id + 1} Route:")
            
            while not routing.IsEnd(index):
                node = manager.IndexToNode(index)
                route.append(node)
                total_students += demands[node]
                
                time_var = time_dimension.CumulVar(index)
                time_at_node = solution.Value(time_var)
                
                if demands[node] > 0:
                    print(f"  Stop {node}: Pick up {demands[node]} students (Total: {total_students}, Time: {time_at_node} min)")
                else:
                    print(f"  Location {node}: Pass through (Time: {time_at_node} min)")
                
                index = solution.Value(routing.NextVar(index))
            
            # Final destination
            final_node = manager.IndexToNode(index)
            route.append(final_node)
            final_time_var = time_dimension.CumulVar(index)
            total_time = solution.Value(final_time_var)
            
            print(f"  End at location {final_node} (Total time: {total_time} min)")
            print(f"  Full route: {' → '.join(map(str, route))}")
            print(f"  Students transported: {total_students}\n")
    else:
        print("No solution found")

if __name__ == "__main__":
    solve_oneway_routing()
