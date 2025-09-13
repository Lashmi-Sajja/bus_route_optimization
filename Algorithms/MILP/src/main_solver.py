import os
import json
import sys
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

# Adjust the path to import from the same directory
import sys
sys.path.append(os.path.dirname(__file__))

from data_loader import load_data
from milp_model import create_model

def format_solution(data, manager, routing, solution, dummy_depot_index):
    """Formats the solution into a dictionary and prints a summary to the console."""
    # Print to original stdout, not the redirected log file
    original_stdout = sys.stdout
    sys.stdout = sys.__stdout__

    print(f'Total Objective: {solution.ObjectiveValue()} minutes')
    
    stop_names = data['stops']['stop_name'].tolist()
    time_matrix = data['time_matrix'].replace('INF', 9999).values.tolist()
    
    output = {
        'total_objective_minutes': int(solution.ObjectiveValue()),
        'routes': {}
    }
    
    total_calculated_time = 0
    
    for vehicle_id in range(routing.vehicles()):
        index = routing.Start(vehicle_id)
        plan_output = f'Route for bus {vehicle_id}:\n'
        route_load = 0
        route_nodes = []
        route_time = 0
        
        # The depot is the starting point
        node_index = manager.IndexToNode(index)
        route_nodes.append({
            'stop_name': stop_names[node_index],
            'load_at_stop': 0, # Initial load is 0 before first drop-off
        })
        plan_output += f' {stop_names[node_index]} ->'
        
        # Iterate through the route until the end
        while True: # Loop indefinitely until a break condition is met
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            node_index = manager.IndexToNode(index)
            
            # Break if we reach the dummy depot (end of the route)
            if node_index == dummy_depot_index:
                break

            # Calculate travel time from previous stop to current stop
            prev_node = manager.IndexToNode(previous_index)
            travel_time = time_matrix[prev_node][node_index]
            if travel_time == 9999:  # Handle INF values
                travel_time = 0
            route_time += travel_time

            # Only add demand if it's a real stop (not the real depot or dummy depot)
            # The real depot (index 0) has 0 demand, so this is fine.
            route_load += data['stops']['student_demand'][node_index]
            stop_info = {
                'stop_name': stop_names[node_index],
                'load_at_stop': int(route_load),
            }
            route_nodes.append(stop_info)
            plan_output += f' {stop_names[node_index]} ->'
        
        plan_output += f' End\n'
        plan_output += f'Total load of the route: {route_load}\n'
        plan_output += f'Total time of the route: {route_time} minutes\n'
        print(plan_output)

        # Only add routes that actually serve stops (i.e., load > 0)
        if route_load > 0:
            total_calculated_time += route_time
            output['routes'][f'bus_{vehicle_id}'] = {
                'stops': route_nodes,
                'total_load': int(route_load),
                'total_time_minutes': int(route_time)
            }
    
    print(f'Sum of individual route times: {total_calculated_time} minutes')
    output['calculated_total_time'] = total_calculated_time
    sys.stdout = original_stdout # Restore stdout
    return output

def main():
    """Entry point of the program."""
    # Redirect stdout to a log file
    output_dir = os.path.join('Algorithms', 'MILP', 'output')
    os.makedirs(output_dir, exist_ok=True)
    log_file_path = os.path.join(output_dir, 'solver_log.log')
    
    original_stdout = sys.stdout
    sys.stdout = open(log_file_path, 'w')

    print("Starting bus route optimization solver...")
    # Load Data
    input_data_path = os.path.join('Algorithms', 'MILP', 'data', 'input')
    data = load_data(input_data_path)
    print("Data loaded successfully.")

    # Create Model
    manager, routing, data_model, dummy_depot_index = create_model(data)
    print("MILP model created.")

    # Set search parameters
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC)
    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH)
    search_parameters.time_limit.FromSeconds(30)
    search_parameters.log_search = True # Enable logging of search progress

    # Solve the problem.
    print("Solving... (This may take a moment)")
    solution = routing.SolveWithParameters(search_parameters)

    # Restore stdout before printing final messages
    sys.stdout = original_stdout

    # Print and save solution.
    if solution:
        print("\nSolution found!")
        formatted_solution = format_solution(data, manager, routing, solution, dummy_depot_index)
        
        output_path = os.path.join(output_dir, 'optimal_routes.json')
        with open(output_path, 'w') as f:
            json.dump(formatted_solution, f, indent=4)
        print(f"\nSolution saved to {output_path}")
        print(f"Solver log saved to {log_file_path}")
        
    else:
        print('No solution found! Try adjusting model parameters or constraints.')

if __name__ == '__main__':
    main()