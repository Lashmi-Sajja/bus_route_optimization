
'''
This is a sample program demonstrating the use of Google OR-Tools for the
bus route optimization problem, based on the project's documented constraints.

To run this code, you need to have the OR-Tools library installed:
`pip install ortools`
'''

from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

def create_data_model():
    """Creates the data for the problem."""
    data = {}
    # Time Matrix: Travel time between locations (in minutes).
    # The last row/column is the depot.
    # Locations: 0: Stop A, 1: Stop B, 2: Stop C, 3: Stop D, 4: Depot
    data['time_matrix'] = [
        [0, 10, 15, 20, 12],
        [10, 0, 8, 18, 20],
        [15, 8, 0, 5, 25],
        [20, 18, 5, 0, 10],
        [12, 20, 25, 10, 0],
    ]
    # Demands: Number of students to pick up at each stop.
    # The depot (last element) has a demand of 0.
    data['demands'] = [5, 12, 8, 15, 0]

    # Time Windows: The allowed pickup time window for each stop (in minutes from start).
    # e.g., (480, 510) means between 8:00 AM and 8:30 AM.
    # The depot has a wide window to allow flexibility.
    data['time_windows'] = [
        (480, 495),  # Stop A: 8:00 - 8:15
        (490, 505),  # Stop B: 8:10 - 8:25
        (485, 500),  # Stop C: 8:05 - 8:20
        (500, 515),  # Stop D: 8:20 - 8:35
        (470, 600),  # Depot
    ]

    # Vehicle Details
    data['num_vehicles'] = 2
    data['vehicle_capacities'] = [25, 30] # Bus 1 has capacity 25, Bus 2 has 30.
    data['depot'] = 4 # The index of the depot in the time_matrix.

    return data

def print_solution(data, manager, routing, solution):
    """Prints the solution to the console."""
    print(f'Objective: {solution.ObjectiveValue()} minutes (total fleet travel time)')

    # Time Dimension
    time_dimension = routing.GetDimensionOrDie('Time')
    total_time = 0

    for vehicle_id in range(data['num_vehicles']):
        index = routing.Start(vehicle_id)
        plan_output = f'Route for vehicle {vehicle_id}:\n'
        route_load = 0
        while not routing.IsEnd(index):
            node_index = manager.IndexToNode(index)
            route_load += data['demands'][node_index]
            time_var = time_dimension.CumulVar(index)
            plan_output += (
                f' Stop {node_index} (Load: {route_load}) ' 
                f'(Time: {solution.Min(time_var)}m) ->')
            index = solution.Value(routing.NextVar(index))

        # Handle the end node (depot)
        time_var = time_dimension.CumulVar(index)
        plan_output += (
            f' Stop {manager.IndexToNode(index)} ' 
            f'(Time: {solution.Min(time_var)}m)\n')
        plan_output += f'Total load of the vehicle: {route_load}\n'
        plan_output += f'Total time of this route: {solution.Min(time_var)}m\n'
        print(plan_output)
        total_time += solution.Min(time_var)
    print(f'Total time of all routes: {total_time}m')


def main():
    """Entry point of the program."""
    # 1. Instantiate the data model
    data = create_data_model()

    # 2. Create the routing index manager.
    # This converts between the solver's internal nodes and the data model's indices.
    manager = pywrapcp.RoutingIndexManager(len(data['time_matrix']),
                                           data['num_vehicles'], data['depot'])

    # 3. Create Routing Model.
    routing = pywrapcp.RoutingModel(manager)


    # --- DEFINE CONSTRAINTS AND OBJECTIVES ---

    # 4. Define the Transit Callback (Primary Objective)
    # This function tells the solver the travel time between any two locations.
    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data['time_matrix'][from_node][to_node]

    transit_callback_index = routing.RegisterTransitCallback(time_callback)
    # This sets the primary goal: minimize the total travel time.
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)


    # 5. Add Capacity Constraint (Hard Constraint)
    # This is the 'Capacity' Dimension from your documentation.
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return data['demands'][from_node]

    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,  # slack for capacity; 0 means no overloading
        data['vehicle_capacities'],  # vehicle capacity array
        True,  # start cumul to zero
        'Capacity')


    # 6. Add Time Window Constraint (Hard Constraint)
    # This is the 'Time' Dimension from your documentation.
    routing.AddDimension(
        transit_callback_index,
        60,  # Allow up to 60 minutes waiting time at a stop
        720, # Maximum total time for any vehicle route
        False, # Don't force start cumul to zero, depot has a window
        'Time')
    time_dimension = routing.GetDimensionOrDie('Time')

    # Add time window constraints for each location except the depot
    for location_idx, time_window in enumerate(data['time_windows']):
        if location_idx == data['depot']:
            continue
        index = manager.NodeToIndex(location_idx)
        time_dimension.CumulVar(index).SetRange(time_window[0], time_window[1])

    # Add time window constraints for each vehicle's start node (depot)
    for vehicle_id in range(data['num_vehicles']):
        index = routing.Start(vehicle_id)
        time_dimension.CumulVar(index).SetRange(data['time_windows'][data['depot']][0],
                                                data['time_windows'][data['depot']][1])


    # 7. Add Fairness Objective (Soft Constraint)
    # As described in your docs, this minimizes the difference between the
    # longest and shortest route.
    # A high coefficient penalizes imbalanced solutions heavily.
    time_dimension.SetGlobalSpanCostCoefficient(100)


    # 8. NOTE on Split Deliveries
    # To allow a stop to be serviced by multiple buses (Split Deliveries),
    # you would use the "passenger unit" transformation.
    # For a stop with 15 students, you would create 15 separate nodes in your
    # data model at the same physical location, each with a demand of 1.
    # The time matrix would be expanded to calculate travel to/from each of
    # these new "passenger" nodes. The time between passenger nodes at the
    # same stop would be 0. The solver would then be free to assign these
    # individual units to different vehicles.


    # 9. Setting first solution heuristic and search parameters
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC)
    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH)
    search_parameters.time_limit.FromSeconds(1)


    # 10. Solve the problem
    solution = routing.SolveWithParameters(search_parameters)

    # 11. Print the solution
    if solution:
        print_solution(data, manager, routing, solution)
    else:
        print('No solution found !')


if __name__ == '__main__':
    main()
