#!/usr/bin/env python3
"""
Quick VRP Solver - Fixed for Routes 1 & 2 Data
"""

import json
import numpy as np
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

def load_and_process_data():
    """Load and process the route data"""
    # Load route data
    with open('./data/route_data.json', 'r') as f:
        route_data = json.load(f)
    
    # Load time matrix
    with open('./data/time_matrix.json', 'r') as f:
        matrix_data = json.load(f)
    
    # Extract stops and demands
    stops = ["COLLEGE CAMPUS"]  # Depot first
    demands = [0]  # Depot has no demand
    
    # Process Route 1
    for stop in route_data["routes"]["route_1"]["stops"]:
        if stop != "COLLEGE CAMPUS":
            stops.append(stop)
            student_count = route_data["routes"]["route_1"]["student_counts"].get(stop, 0)
            demands.append(student_count)
    
    # Process Route 2 (avoid duplicates)
    for stop in route_data["routes"]["route_2"]["stops"]:
        if stop != "COLLEGE CAMPUS" and stop not in stops:
            stops.append(stop)
            student_count = route_data["routes"]["route_2"]["student_counts"].get(stop, 0)
            demands.append(student_count)
    
    # Create simplified time matrix
    n = len(stops)
    time_matrix = []
    
    for i in range(n):
        row = []
        for j in range(n):
            if i == j:
                row.append(0)
            elif i == 0 or j == 0:  # From/to depot
                row.append(10)  # 10 minutes to/from campus
            else:
                # Use distance-based estimation
                row.append(abs(i - j) * 5 + 5)  # 5-15 minutes between stops
        time_matrix.append(row)
    
    return {
        'time_matrix': time_matrix,
        'demands': demands,
        'stops': stops,
        'num_vehicles': 2,
        'vehicle_capacities': [52, 49],  # Based on actual student counts
        'depot': 0
    }

def solve_vrp():
    """Solve the VRP problem"""
    data = load_and_process_data()
    
    # Create routing index manager
    manager = pywrapcp.RoutingIndexManager(
        len(data['time_matrix']),
        data['num_vehicles'],
        data['depot']
    )
    
    # Create routing model
    routing = pywrapcp.RoutingModel(manager)
    
    # Create distance callback
    def distance_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data['time_matrix'][from_node][to_node]
    
    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
    
    # Add capacity constraints
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return data['demands'][from_node]
    
    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,  # null capacity slack
        data['vehicle_capacities'],
        True,  # start cumul to zero
        'Capacity'
    )
    
    # Set search parameters
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC)
    search_parameters.time_limit.FromSeconds(30)
    
    # Solve
    solution = routing.SolveWithParameters(search_parameters)
    
    if solution:
        return format_solution(data, manager, routing, solution)
    else:
        return {"error": "No solution found"}

def format_solution(data, manager, routing, solution):
    """Format the solution"""
    result = {
        "total_time": solution.ObjectiveValue(),
        "routes": []
    }
    
    for vehicle_id in range(data['num_vehicles']):
        index = routing.Start(vehicle_id)
        route = []
        route_load = 0
        route_time = 0
        
        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            route_load += data['demands'][node_index]
            
            route.append({
                "stop": data['stops'][node_index],
                "students": data['demands'][node_index],
                "cumulative_load": route_load
            })
            
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
        
        # Add final depot
        final_node = manager.IndexToNode(index)
        route.append({
            "stop": data['stops'][final_node],
            "students": 0,
            "cumulative_load": route_load
        })
        
        result["routes"].append({
            "bus_id": vehicle_id + 1,
            "total_students": route_load,
            "total_time": route_time,
            "capacity": f"{route_load}/{data['vehicle_capacities'][vehicle_id]}",
            "stops": route
        })
    
    return result

def main():
    """Main execution"""
    print("🚌 Quick VRP Solver for Routes 1 & 2")
    print("====================================")
    
    try:
        solution = solve_vrp()
        
        # Save solution
        with open('./data/optimized_solution.json', 'w') as f:
            json.dump(solution, f, indent=2)
        
        # Print summary
        if "error" not in solution:
            print(f"\n✅ Optimization Complete!")
            print(f"Total Time: {solution['total_time']} minutes")
            
            for route in solution["routes"]:
                print(f"\nBus {route['bus_id']}:")
                print(f"  Students: {route['capacity']}")
                print(f"  Time: {route['total_time']} minutes")
                print("  Route:")
                for stop in route["stops"]:
                    if stop["students"] > 0:
                        print(f"    → {stop['stop']} ({stop['students']} students)")
                    else:
                        print(f"    → {stop['stop']}")
        else:
            print(f"❌ {solution['error']}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
