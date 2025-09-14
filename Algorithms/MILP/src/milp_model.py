from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import numpy as np

def create_data_model(data):
    """Prepares the data into a dictionary format that OR-Tools can use."""
    data_model = {}
    
    # Convert time matrix from DataFrame to list of lists, handling 'INF'
    time_matrix_df = data['time_matrix'].replace('INF', -1) # Use -1 for unconnected nodes
    time_matrix = time_matrix_df.values.tolist()
    
    # --- OCVRP (Open CVRP) Modification: Add a dummy depot for open-ended routes ---
    # All routes will end at this dummy node at zero cost.
    num_locations = len(time_matrix)
    dummy_depot_index = num_locations  # This will be the index of our new dummy node
    
    # Add a new row of zeros for travel time *to* the dummy depot from all real locations
    for i in range(num_locations):
        time_matrix[i].append(0)
    
    # Add a new column of zeros for travel time *from* the dummy depot to all locations (including itself)
    time_matrix.append([0] * (num_locations + 1))

    data_model['time_matrix'] = time_matrix
    # Add zero demand for the dummy depot
    data_model['demands'] = data['stops']['student_demand'].tolist() + [0] 
    data_model['bus_capacities'] = data['buses']['capacity'].tolist()
    data_model['num_buses'] = len(data['buses'])
    data_model['depot'] = 0 # The real depot is at index 0
    data_model['num_locations'] = len(data_model['time_matrix']) # Total locations including dummy
    
    # Add time windows for each location (excluding dummy depot)
    time_windows = []
    for _, stop in data['stops'].iterrows():
        time_windows.append((int(stop['earliest_arrival']), int(stop['latest_arrival'])))
    
    data_model['time_windows'] = time_windows
    
    return data_model, dummy_depot_index

def create_model(data):
    """
    Builds the OCVRP model using Google OR-Tools with time window constraints.

    Args:
        data (dict): A dictionary of pandas DataFrames from the data_loader.

    Returns:
        A tuple containing the routing index manager, the routing model, and the data model dict.
    """
    data_model, dummy_depot_index = create_data_model(data)

    # Create the routing index manager.
    # The manager now includes the dummy depot in its location count.
    # All vehicles start at the real depot (0) and end at the dummy depot (dummy_depot_index).
    starts = [data_model['depot']] * data_model['num_buses']
    ends = [dummy_depot_index] * data_model['num_buses']

    manager = pywrapcp.RoutingIndexManager(data_model['num_locations'],
                                           data_model['num_buses'], 
                                           starts, 
                                           ends)

    # Create Routing Model.
    routing = pywrapcp.RoutingModel(manager)

    # --- Define Callbacks ---

    # Time callback: Returns the travel time between two nodes.
    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        # Return a very high cost for unconnected nodes to prevent solver from using them
        if data_model['time_matrix'][from_node][to_node] == -1:
            return 9999999 # A large number representing infinity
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

    # Time Window Constraints
    routing.AddDimension(
        transit_callback_index,
        30,  # allow waiting time
        540,  # maximum time per vehicle (9 hours in minutes)
        False,  # Don't force start cumul to zero
        'Time')
    
    time_dimension = routing.GetDimensionOrDie('Time')
    
    # Add time window constraints for each location
    for location_idx in range(data_model['num_locations'] - 1):  # Exclude dummy depot
        if location_idx < len(data_model['time_windows']):
            index = manager.NodeToIndex(location_idx)
            time_dimension.CumulVar(index).SetRange(
                data_model['time_windows'][location_idx][0],
                data_model['time_windows'][location_idx][1]
            )

    # Add time window for depot (start time)
    depot_idx = manager.NodeToIndex(0)
    time_dimension.CumulVar(depot_idx).SetRange(360, 420)  # 6:00 AM to 7:00 AM

    # --- OCVRP Finalization ---
    # By setting a high penalty for any node not visited, we ensure all stops are served.
    # The dummy depot allows routes to end without returning to the real depot.
    penalty = 100000
    # Add disjunctions for all *real* nodes (excluding real depot and dummy depot)
    for node in range(1, data_model['num_locations'] - 1): 
        routing.AddDisjunction([manager.NodeToIndex(node)], penalty)

    return manager, routing, data_model, dummy_depot_index
