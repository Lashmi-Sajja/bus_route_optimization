#!/usr/bin/env python3
"""
Drop-off Route Solver - Start at College, End at Last Stop
No return to college required
"""

import json
import numpy as np
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

def load_and_process_data():
    """Load and process the route data for drop-off"""
    # Load route data
    with open('./data/route_data.json', 'r') as f:
        route_data = json.load(f)
    
    # Extract stops and demands
    stops = ["COLLEGE CAMPUS"]  # Start point
    demands = [52 + 49]  # College starts with all students
    
    # Process Route 1 stops (excluding college)
    route1_stops = []
    for stop in route_data["routes"]["route_1"]["stops"]:
        if stop != "COLLEGE CAMPUS":
            stops.append(stop)
            student_count = route_data["routes"]["route_1"]["student_counts"].get(stop, 0)
            demands.append(-student_count)  # Negative = drop off students
            route1_stops.append(len(stops) - 1)
    
    # Process Route 2 stops (excluding college and duplicates)
    route2_stops = []
    for stop in route_data["routes"]["route_2"]["stops"]:
        if stop != "COLLEGE CAMPUS" and stop not in stops:
            stops.append(stop)
            student_count = route_data["routes"]["route_2"]["student_counts"].get(stop, 0)
            demands.append(-student_count)  # Negative = drop off students
            route2_stops.append(len(stops) - 1)
    
    # Create time matrix (no return to college needed)
    n = len(stops)
    time_matrix = []
    
    for i in range(n):
        row = []
        for j in range(n):
            if i == j:
                row.append(0)
            elif i == 0:  # From college to any stop
                row.append(10 + j * 2)  # Increasing time from college
            else:
                # Between stops
                row.append(abs(i - j) * 3 + 5)
        time_matrix.append(row)
    
    return {
        'time_matrix': time_matrix,
        'demands': demands,
        'stops': stops,
        'num_vehicles': 2,
        'vehicle_capacities': [52, 49],  # Start with full capacity
        'starts': [0, 0],  # Both start at college
        'ends': [len(stops)-1, len(stops)-2]  # End at different last stops
    }

def solve_drop_off_vrp():
    """Solve VRP for drop-off routes"""
    data = load_and_process_data()
    
    # Create routing index manager with different start/end points
    manager = pywrapcp.RoutingIndexManager(
        len(data['time_matrix']),
        data['num_vehicles'],
        data['starts'],  # Start points
        data['ends']     # End points (different for each vehicle)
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
    
    # Add capacity constraints (for drop-off, capacity decreases)
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return data['demands'][from_node]
    
    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,  # null capacity slack
        data['vehicle_capacities'],
        False,  # don't start cumul to zero (we start full)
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
        return format_drop_off_solution(data, manager, routing, solution)
    else:
        return {"error": "No solution found"}

def format_drop_off_solution(data, manager, routing, solution):
    """Format the drop-off solution"""
    result = {
        "total_time": solution.ObjectiveValue(),
        "route_type": "DROP_OFF",
        "routes": []
    }
    
    for vehicle_id in range(data['num_vehicles']):
        index = routing.Start(vehicle_id)
        route = []
        students_remaining = data['vehicle_capacities'][vehicle_id]
        route_time = 0
        
        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            students_dropped = abs(data['demands'][node_index]) if data['demands'][node_index] < 0 else 0
            students_remaining -= students_dropped
            
            route.append({
                "stop": data['stops'][node_index],
                "students_dropped": students_dropped,
                "students_remaining": students_remaining
            })
            
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            if not routing.IsEnd(index):
                route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
        
        # Add final stop (end point)
        final_node = manager.IndexToNode(index)
        final_drop = abs(data['demands'][final_node]) if data['demands'][final_node] < 0 else 0
        students_remaining -= final_drop
        
        route.append({
            "stop": data['stops'][final_node],
            "students_dropped": final_drop,
            "students_remaining": students_remaining
        })
        
        result["routes"].append({
            "bus_id": vehicle_id + 1,
            "start_point": data['stops'][data['starts'][vehicle_id]],
            "end_point": data['stops'][final_node],
            "total_students_dropped": data['vehicle_capacities'][vehicle_id] - students_remaining,
            "total_time": route_time,
            "stops": route
        })
    
    return result

def main():
    """Main execution for drop-off routes"""
    print("🚌 Drop-off Route Optimization")
    print("Start: COLLEGE CAMPUS → End: Last Stop")
    print("=====================================")
    
    try:
        solution = solve_drop_off_vrp()
        
        # Save solution
        with open('./data/drop_off_solution.json', 'w') as f:
            json.dump(solution, f, indent=2)
        
        # Print summary
        if "error" not in solution:
            print(f"\n✅ Drop-off Routes Optimized!")
            print(f"Total Time: {solution['total_time']} minutes")
            
            for route in solution["routes"]:
                print(f"\nBus {route['bus_id']}:")
                print(f"  Route: {route['start_point']} → {route['end_point']}")
                print(f"  Students Dropped: {route['total_students_dropped']}")
                print(f"  Travel Time: {route['total_time']} minutes")
                print("  Drop-off Sequence:")
                
                for stop in route["stops"]:
                    if stop["students_dropped"] > 0:
                        print(f"    → {stop['stop']}: Drop {stop['students_dropped']} students ({stop['students_remaining']} remaining)")
                    elif stop["stop"] == "COLLEGE CAMPUS":
                        print(f"    🏫 {stop['stop']}: Start with {stop['students_remaining']} students")
                    else:
                        print(f"    → {stop['stop']}: Pass through ({stop['students_remaining']} remaining)")
        else:
            print(f"❌ {solution['error']}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
