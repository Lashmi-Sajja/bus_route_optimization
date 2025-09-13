import os
import json
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

# Adjust the path to import from the parent directory
import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '.')))

from data_loader import load_data
from milp_model import create_model

def format_solution(data, manager, routing, solution):
    """Formats the solution into a dictionary and prints it to the console."""
    print(f'Objective: {solution.ObjectiveValue()}')
    
    # Create a mapping from stop index to stop name for readability
    stop_names = data['stops']['stop_name'].tolist()

    output = {
        'objective_value_minutes': int(solution.ObjectiveValue()),
        'routes': {}
    }
    
    time_dimension = routing.GetDimensionOrDie('Time')
    
    for vehicle_id in range(routing.vehicles()):
        index = routing.Start(vehicle_id)
        plan_output = f'Route for bus {vehicle_id}:\n'
        route_load = 0
        route_nodes = []
        
        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            route_load += data['stops']['student_demand'][node_index]
            time_var = time_dimension.CumulVar(index)
            
            stop_info = {
                'stop_name': stop_names[node_index],
                'load_at_stop': int(route_load),
                'arrival_time': int(solution.Min(time_var)),
                'departure_time': int(solution.Max(time_var))
            }
            route_nodes.append(stop_info)
            
            plan_output += f' {stop_names[node_index]} (Time:{solution.Min(time_var)}min) ->'
            index = solution.Value(routing.NextVar(index))
        
        # Add the final depot stop
        node_index = manager.IndexToNode(index)
        time_var = time_dimension.CumulVar(index)
        route_nodes.append({
            'stop_name': stop_names[node_index],
            'load_at_stop': int(route_load),
            'arrival_time': int(solution.Min(time_var)),
            'departure_time': int(solution.Max(time_var))
        })
        plan_output += f' {stop_names[node_index]} (Time:{solution.Min(time_var)}min)\n'
        
        plan_output += f'Total load of the route: {route_load}\n'
        plan_output += f'Total time of the route: {solution.Min(time_var)}min\n'
        print(plan_output)

        if route_load > 0: # Only add routes that are used
            output['routes'][f'bus_{vehicle_id}'] = {
                'stops': route_nodes,
                'total_load': int(route_load),
                'total_time_minutes': int(solution.Min(time_var))
            }
        
    return output

def main():
    """Entry point of the program."""
    # Load Data
    # Running from project root, so path is relative to that
    input_data_path = os.path.join('Algorithms', 'MILP', 'data', 'input')
    data = load_data(input_data_path)

    # Create Model
    manager, routing, data_model = create_model(data)

    # Set search parameters
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC)
    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH)
    search_parameters.time_limit.FromSeconds(30)

    # Solve the problem.
    solution = routing.SolveWithParameters(search_parameters)

    # Print and save solution.
    if solution:
        print("Solution found!\n")
        formatted_solution = format_solution(data, manager, routing, solution)
        
        output_dir = os.path.join('Algorithms', 'MILP', 'output')
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        output_path = os.path.join(output_dir, 'optimal_routes.json')
        with open(output_path, 'w') as f:
            json.dump(formatted_solution, f, indent=4)
        print(f"\nSolution saved to {output_path}")
        
    else:
        print('No solution found ! Try adjusting model parameters or constraints.')


if __name__ == '__main__':
    main()
