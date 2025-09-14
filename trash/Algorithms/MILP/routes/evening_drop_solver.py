#!/usr/bin/env python3
"""
Simplified MILP solver for evening bus drop-off optimization.
Uses foundation data to create optimal routes from college to student stops.
"""

import pandas as pd
import json
import numpy as np
import os
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

def load_milp_data():
    """Load processed MILP data."""
    input_dir = "Algorithms/MILP/data/input"
    
    buses_df = pd.read_csv(f"{input_dir}/buses.csv")
    stops_df = pd.read_csv(f"{input_dir}/stops.csv")
    time_matrix_df = pd.read_csv(f"{input_dir}/time_matrix.csv", index_col=0)
    
    return {
        'buses': buses_df,
        'stops': stops_df,
        'time_matrix': time_matrix_df
    }

def create_data_model(data):
    """Create simplified data model for evening drop-off."""
    # Convert time matrix, handle INF values
    time_matrix_df = data['time_matrix'].replace('INF', 9999)
    time_matrix = time_matrix_df.values.tolist()
    
    # Add dummy depot for open routes (buses don't return to college)
    num_locations = len(time_matrix)
    dummy_depot_index = num_locations
    
    # Add zero cost to reach dummy depot from any location
    for i in range(num_locations):
        time_matrix[i].append(0)
    
    # Add dummy depot row
    time_matrix.append([0] * (num_locations + 1))
    
    data_model = {
        'time_matrix': time_matrix,
        'demands': data['stops']['student_demand'].tolist() + [0],
        'bus_capacities': data['buses']['capacity'].tolist(),
        'num_buses': len(data['buses']),
        'depot': 0,  # College Campus
        'num_locations': len(time_matrix)
    }
    
    return data_model, dummy_depot_index

def solve_evening_routes(data):
    """Solve the evening drop-off routing problem."""
    data_model, dummy_depot_index = create_data_model(data)
    
    # Create routing manager
    starts = [data_model['depot']] * data_model['num_buses']
    ends = [dummy_depot_index] * data_model['num_buses']
    
    manager = pywrapcp.RoutingIndexManager(
        data_model['num_locations'],
        data_model['num_buses'],
        starts,
        ends
    )
    
    # Create routing model
    routing = pywrapcp.RoutingModel(manager)
    
    # Time callback
    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data_model['time_matrix'][from_node][to_node]
    
    transit_callback_index = routing.RegisterTransitCallback(time_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    # Demand callback
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return data_model['demands'][from_node]
    
    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    
    # Add capacity constraint
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,  # null capacity slack
        data_model['bus_capacities'],
        True,  # start cumul to zero
        'Capacity'
    )
    
    # Add penalty for unvisited nodes
    penalty = 100000
    for node in range(1, data_model['num_locations'] - 1):
        routing.AddDisjunction([manager.NodeToIndex(node)], penalty)
    
    # Set search parameters
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC)
    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH)
    search_parameters.time_limit.FromSeconds(60)
    
    # Solve
    print("Solving evening drop-off routes...")
    solution = routing.SolveWithParameters(search_parameters)
    
    return manager, routing, solution, data_model, dummy_depot_index

def format_solution(data, manager, routing, solution, data_model, dummy_depot_index):
    """Format and display the solution."""
    if not solution:
        print("No solution found!")
        return None
    
    print(f"\nTotal Objective: {solution.ObjectiveValue()} minutes")
    
    stop_names = data['stops']['stop_name'].tolist()
    output = {
        'total_objective_minutes': int(solution.ObjectiveValue()),
        'routes': {},
        'summary': {
            'total_students_served': 0,
            'buses_used': 0,
            'average_route_time': 0
        }
    }
    
    total_students = 0
    total_time = 0
    buses_used = 0
    
    for vehicle_id in range(routing.vehicles()):
        index = routing.Start(vehicle_id)
        route_load = 0
        route_time = 0
        route_stops = []
        
        # Start at college
        node_index = manager.IndexToNode(index)
        route_stops.append({
            'stop_name': stop_names[node_index],
            'students_dropped': 0,
            'cumulative_load': 0
        })
        
        # Follow the route
        while not routing.IsEnd(index):
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            node_index = manager.IndexToNode(index)
            
            # Break if we reach dummy depot
            if node_index == dummy_depot_index:
                break
            
            # Calculate travel time
            prev_node = manager.IndexToNode(previous_index)
            travel_time = data_model['time_matrix'][prev_node][node_index]
            if travel_time < 9999:
                route_time += travel_time
            
            # Add student demand
            students_at_stop = data['stops']['student_demand'][node_index]
            route_load += students_at_stop
            
            route_stops.append({
                'stop_name': stop_names[node_index],
                'students_dropped': int(students_at_stop),
                'cumulative_load': int(route_load)
            })
        
        # Only include routes that serve students
        if route_load > 0:
            buses_used += 1
            total_students += route_load
            total_time += route_time
            
            output['routes'][f'bus_{vehicle_id}'] = {
                'stops': route_stops,
                'total_students': int(route_load),
                'total_time_minutes': int(route_time)
            }
            
            print(f"\nBus {vehicle_id}:")
            for stop in route_stops:
                print(f"  -> {stop['stop_name']} (Drop: {stop['students_dropped']}, Total: {stop['cumulative_load']})")
            print(f"  Total students: {route_load}, Time: {route_time} minutes")
    
    # Update summary
    output['summary'] = {
        'total_students_served': int(total_students),
        'buses_used': buses_used,
        'average_route_time': int(total_time / buses_used) if buses_used > 0 else 0
    }
    
    print(f"\n=== SUMMARY ===")
    print(f"Total students served: {total_students}")
    print(f"Buses used: {buses_used}")
    print(f"Average route time: {output['summary']['average_route_time']} minutes")
    
    return output

def main():
    """Main function."""
    print("Evening Bus Drop-off Optimization")
    print("=" * 40)
    
    # Load data
    data = load_milp_data()
    print(f"Loaded data: {len(data['stops'])} stops, {len(data['buses'])} buses")
    print(f"Total students: {data['stops']['student_demand'].sum()}")
    
    # Solve
    manager, routing, solution, data_model, dummy_depot_index = solve_evening_routes(data)
    
    # Format and save results
    if solution:
        result = format_solution(data, manager, routing, solution, data_model, dummy_depot_index)
        
        # Save results
        output_dir = "Algorithms/MILP/output"
        os.makedirs(output_dir, exist_ok=True)
        
        output_path = f"{output_dir}/evening_routes.json"
        with open(output_path, 'w') as f:
            json.dump(result, f, indent=2)
        
        print(f"\nResults saved to: {output_path}")
    else:
        print("No solution found. Try adjusting parameters.")

if __name__ == "__main__":
    main()
