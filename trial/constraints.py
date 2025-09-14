"""
Constraints module for one-way bus routing
Based on Durga's modular approach
"""

def add_capacity_constraint(routing, data, manager):
    """Add capacity constraint to routing model"""
    
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return data['demands'][from_node]
    
    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,  # null capacity slack
        data['vehicle_capacities'],  # vehicle maximum capacities
        True,  # start cumul to zero
        'Capacity'
    )

def add_time_windows(routing, data, manager):
    """Add time window constraints"""
    
    def time_callback(from_index, to_index):
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return data['time_matrix'][from_node][to_node]
    
    transit_callback_index = routing.RegisterTransitCallback(time_callback)
    
    # Add time dimension
    routing.AddDimension(
        transit_callback_index,
        30,  # allow waiting time
        300,  # maximum time per vehicle
        False,  # don't force start cumul to zero
        'Time'
    )
    
    time_dimension = routing.GetDimensionOrDie('Time')
    
    # Add time windows for each location
    for location_idx, time_window in enumerate(data.get('time_windows', [])):
        if location_idx == data['depot']:
            continue
        index = manager.NodeToIndex(location_idx)
        time_dimension.CumulVar(index).SetRange(time_window[0], time_window[1])

def add_precedence_constraint(routing, manager, pickup_node, delivery_nodes):
    """Force pickup before any delivery"""
    
    pickup_index = manager.NodeToIndex(pickup_node)
    
    for delivery_node in delivery_nodes:
        delivery_index = manager.NodeToIndex(delivery_node)
        routing.solver().Add(
            routing.ActiveVar(pickup_index) <= routing.ActiveVar(delivery_index)
        )
