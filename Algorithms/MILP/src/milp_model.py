from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

def create_data_model(data):
    """Converts the pandas DataFrames into a dictionary that OR-Tools can use."""
    data_model = {}
    data_model['time_matrix'] = data['time_matrix'].values.tolist()
    data_model['demands'] = data['stops']['student_demand'].tolist()
    data_model['bus_capacities'] = data['buses']['capacity'].tolist()
    
    # OR-Tools expects time windows as a list of tuples [(start, end), ...]
    time_windows = []
    for i, row in data['stops'].iterrows():
        time_windows.append(
            (int(row['earliest_arrival']), int(row['latest_arrival']))
        )
    data_model['time_windows'] = time_windows
    
    data_model['num_buses'] = len(data['buses'])
    data_model['depot'] = 0  # The depot is the first stop in our list
    return data_model


def create_model(data):
    """
    Builds the CVRPTW model using Google OR-Tools.

    Args:
        data (dict): A dictionary of pandas DataFrames from the data_loader.

    Returns:
        A tuple containing the routing index manager, the routing model, and the data model dict.
    """
    data_model = create_data_model(data)

    # Create the routing index manager.
    manager = pywrapcp.RoutingIndexManager(len(data_model['time_matrix']),
                                           data_model['num_buses'], data_model['depot'])

    # Create Routing Model.
    routing = pywrapcp.RoutingModel(manager)

    # --- Define Callbacks ---

    # Time callback: Returns the travel time between two nodes.
    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data_model['time_matrix'][from_node][to_node]

    transit_callback_index = routing.RegisterTransitCallback(time_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    # Demand callback: Returns the demand of a node.
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return data_model['demands'][from_node]

    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)

    # --- Add Constraints ---

    # Capacity Constraint
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,  # null capacity slack
        data_model['bus_capacities'],
        True,  # start cumul to zero
        'Capacity')

    # Time Window Constraint
    time_dimension_name = 'Time'
    routing.AddDimension(
        transit_callback_index,
        30,  # allow 30 minutes waiting time at each stop
        9999,  # maximum time per vehicle route
        False,  # do not force start cumul to zero
        time_dimension_name)
    time_dimension = routing.GetDimensionOrDie(time_dimension_name)

    # Add time window constraints for each location except the depot
    for location_idx, time_window in enumerate(data_model['time_windows']):
        if location_idx == data_model['depot']:
            continue
        index = manager.NodeToIndex(location_idx)
        time_dimension.CumulVar(index).SetRange(time_window[0], time_window[1])

    # Add time window constraints for each vehicle's start node
    depot_idx = data_model['depot']
    for vehicle_id in range(data_model['num_buses']):
        index = routing.Start(vehicle_id)
        time_dimension.CumulVar(index).SetRange(
            data_model['time_windows'][depot_idx][0],
            data_model['time_windows'][depot_idx][1])

    # Instantiate route start and end times to produce feasible times.
    for i in range(data_model['num_buses']):
        routing.AddVariableMinimizedByFinalizer(
            time_dimension.CumulVar(routing.Start(i)))
        routing.AddVariableMinimizedByFinalizer(
            time_dimension.CumulVar(routing.End(i)))

    return manager, routing, data_model
