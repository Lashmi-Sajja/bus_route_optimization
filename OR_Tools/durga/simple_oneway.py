"""
Simple one-way routing: School to student pickups (no return).
"""

import pandas as pd
import numpy as np
from ortools.constraint_solver import routing_enums_pb2, pywrapcp

def solve_pickup_route():
    """Solve morning pickup route: School → Student locations."""
    
    # Simple test data
    num_locations = 6  # School + 5 pickup points
    
    # Distance matrix (km * 100 for integer math)
    distance_matrix = [
        [0, 500, 800, 1200, 600, 400],    # From school (0)
        [500, 0, 300, 700, 800, 900],    # From location 1
        [800, 300, 0, 400, 500, 600],    # From location 2  
        [1200, 700, 400, 0, 300, 800],   # From location 3
        [600, 800, 500, 300, 0, 500],    # From location 4
        [400, 900, 600, 800, 500, 0]     # From location 5
    ]
    
    # Time matrix (minutes)
    time_matrix = [
        [0, 8, 12, 18, 10, 6],
        [8, 0, 5, 12, 15, 16],
        [12, 5, 0, 7, 9, 11],
        [18, 12, 7, 0, 5, 14],
        [10, 15, 9, 5, 0, 8],
        [6, 16, 11, 14, 8, 0]
    ]
    
    # Students at each location (0 = school, others = pickup points)
    demands = [0, 12, 18, 8, 15, 10]  # Total: 63 students
    
    num_vehicles = 2
    vehicle_capacities = [35, 35]
    
    print("=== MORNING PICKUP ROUTES ===")
    print("School (0) → Student pickup points")
    print(f"Total students: {sum(demands)}, Buses: {num_vehicles}\n")
    
    # Create routing model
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
    routing.AddDimension(time_callback_index, 0, 60, True, 'Time')
    
    # Add capacity constraint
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
    
    solution = routing.SolveWithParameters(search_parameters)
    
    if solution:
        time_dimension = routing.GetDimensionOrDie('Time')
        
        for vehicle_id in range(num_vehicles):
            index = routing.Start(vehicle_id)
            route_distance = 0
            route_students = 0
            
            print(f"Bus {vehicle_id + 1}:")
            print("  Start at School (0) - 7:00 AM")
            
            while not routing.IsEnd(index):
                node = manager.IndexToNode(index)
                route_students += demands[node]
                
                time_var = time_dimension.CumulVar(index)
                time_minutes = solution.Value(time_var)
                arrival_time = f"7:{time_minutes:02d} AM"
                
                if node == 0:
                    print(f"    Location {node}: School departure")
                else:
                    print(f"    Location {node}: Pick up {demands[node]} students (Total: {route_students}) - {arrival_time}")
                
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                
                if not routing.IsEnd(index):
                    from_node = manager.IndexToNode(previous_index)
                    to_node = manager.IndexToNode(index)
                    route_distance += distance_matrix[from_node][to_node]
            
            # Final stop
            final_node = manager.IndexToNode(index)
            final_time_var = time_dimension.CumulVar(index)
            final_time = solution.Value(final_time_var)
            final_arrival = f"7:{final_time:02d} AM"
            
            print(f"    Arrive at School with {route_students} students - {final_arrival}")
            print(f"    Total distance: {route_distance/100:.1f} km")
            print(f"    Total time: {final_time} minutes\n")
            
    else:
        print("No solution found")

if __name__ == "__main__":
    solve_pickup_route()
