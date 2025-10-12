
from ortools.constraint_solver import pywrapcp

def add_capacity_constraint(routing, data, manager):
    """Adds the capacity constraint to the routing model."""
    def demand_callback(from_index):
        from_node = manager.IndexToNode(from_index)
        return data['demands'][from_node]

    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index, 0, data['vehicle_capacities'], True, 'Capacity'
    )
    print("Capacity constraint added.")

def add_bus_usage_constraint(routing, data):
    """Adds the constraint to encourage bus usage."""
    # Use a reasonable fixed cost to encourage balanced usage
    for i in range(data["num_vehicles"]):
        routing.SetFixedCostOfVehicle(100, i)
    print("Bus usage constraint added.")
