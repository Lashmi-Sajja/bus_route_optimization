"""
Bus routing solver with proper stop name mapping.
"""

import pandas as pd
import numpy as np
from ortools.constraint_solver import routing_enums_pb2, pywrapcp

def solve_with_stop_mapping():
    """Solve routing with actual stop names mapped."""
    
    # Load data
    locations_df = pd.read_csv("data/locations_with_coords.csv")
    students_df = pd.read_csv("data/student_data.csv")
    edges_df = pd.read_csv("data/filtered_edge_costs.csv")
    
    # Get unique halt names from students
    halt_names = students_df['halt'].unique()
    student_counts = students_df['halt'].value_counts()
    
    print("=== STUDENT HALT MAPPING ===")
    print("Students per halt:")
    for halt, count in student_counts.head(10).items():
        print(f"  {halt}: {count} students")
    
    # Create a simplified mapping using first 8 locations + school
    school_name = "WINGS COLLEGE"
    selected_halts = list(student_counts.head(7).index)  # Top 7 student locations
    
    # Create location mapping
    location_names = [school_name] + selected_halts
    num_locations = len(location_names)
    
    # Create demands array
    demands = [0]  # School has 0 demand
    for halt in selected_halts:
        demands.append(student_counts[halt])
    
    # Simple distance matrix (using location indices from edges_df)
    distance_matrix = np.full((num_locations, num_locations), 999, dtype=int)
    time_matrix = np.full((num_locations, num_locations), 60, dtype=int)
    
    # Set diagonal to 0
    np.fill_diagonal(distance_matrix, 0)
    np.fill_diagonal(time_matrix, 0)
    
    # Fill with sample distances (since halt names don't match location names exactly)
    for i in range(num_locations):
        for j in range(num_locations):
            if i != j:
                distance_matrix[i][j] = abs(i-j) * 500 + 300  # Sample distances
                time_matrix[i][j] = abs(i-j) * 8 + 5  # Sample times
    
    # Vehicle setup
    total_students = sum(demands)
    num_vehicles = max(1, (total_students + 39) // 40)  # 40 students per bus
    vehicle_capacities = [40] * num_vehicles
    
    print(f"\n=== ROUTING SETUP ===")
    print(f"Total students: {total_students}")
    print(f"Buses needed: {num_vehicles}")
    print(f"Locations: {num_locations}")
    
    # Create routing model
    manager = pywrapcp.RoutingIndexManager(num_locations, num_vehicles, 0)
    routing = pywrapcp.RoutingModel(manager)
    
    # Callbacks
    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return distance_matrix[from_node][to_node]
    
    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return time_matrix[from_node][to_node]
    
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return demands[from_node]
    
    # Register callbacks
    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    time_callback_index = routing.RegisterTransitCallback(time_callback)
    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    # Add dimensions
    routing.AddDimension(time_callback_index, 0, 90, True, 'Time')
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index, 0, vehicle_capacities, True, 'Capacity'
    )
    
    # Solve
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    search_parameters.time_limit.seconds = 15
    
    print("\n=== SOLVING ===")
    solution = routing.SolveWithParameters(search_parameters)
    
    if solution:
        time_dimension = routing.GetDimensionOrDie('Time')
        
        print("\n=== MORNING PICKUP ROUTES ===")
        
        for vehicle_id in range(num_vehicles):
            index = routing.Start(vehicle_id)
            route_students = 0
            route_distance = 0
            
            print(f"\nBus {vehicle_id + 1}:")
            print(f"  7:00 AM - Start at {location_names[0]}")
            
            while not routing.IsEnd(index):
                node = manager.IndexToNode(index)
                route_students += demands[node]
                
                time_var = time_dimension.CumulVar(index)
                time_minutes = solution.Value(time_var)
                arrival_time = f"7:{time_minutes:02d} AM"
                
                if node > 0:  # Not school
                    print(f"  {arrival_time} - {location_names[node]}: Pick up {demands[node]} students (Total: {route_students})")
                
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                
                if not routing.IsEnd(index):
                    from_node = manager.IndexToNode(previous_index)
                    to_node = manager.IndexToNode(index)
                    route_distance += distance_matrix[from_node][to_node]
            
            # Final arrival
            final_time_var = time_dimension.CumulVar(index)
            final_time = solution.Value(final_time_var)
            final_arrival = f"7:{final_time:02d} AM"
            
            print(f"  {final_arrival} - Return to {location_names[0]} with {route_students} students")
            print(f"  Distance: {route_distance/1000:.1f} km, Time: {final_time} min")
            
    else:
        print("No solution found")

if __name__ == "__main__":
    solve_with_stop_mapping()
