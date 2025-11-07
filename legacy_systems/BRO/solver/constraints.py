"""
Constraints Module
Person 1: VRP Solver Core Developer

Handles capacity and demand constraints for the CVRP problem
"""

from ortools.constraint_solver import pywrapcp


class ConstraintManager:
    def __init__(self, routing, manager, data_model):
        self.routing = routing
        self.manager = manager
        self.data_model = data_model
    
    def add_capacity_constraint(self, demand_callback_index):
        """Add capacity constraint to ensure buses don't exceed capacity"""
        self.routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            self.data_model['vehicle_capacities'],  # vehicle maximum capacities
            True,  # start cumul to zero
            'Capacity'
        )
        
        # Get capacity dimension
        capacity_dimension = self.routing.GetDimensionOrDie('Capacity')
        
        # Add slack to make problem more flexible
        for vehicle_id in range(self.data_model['num_vehicles']):
            capacity_dimension.SetCumulVarSoftUpperBound(
                self.routing.End(vehicle_id), 
                self.data_model['vehicle_capacities'][vehicle_id], 
                100000  # penalty for exceeding capacity
            )
    
    def add_time_constraint(self, time_callback_index, max_route_time=120):
        """Add time constraint to limit maximum route duration"""
        self.routing.AddDimension(
            time_callback_index,
            0,  # no slack
            max_route_time,  # maximum time per route (minutes)
            True,  # start cumul to zero
            'Time'
        )
        
        time_dimension = self.routing.GetDimensionOrDie('Time')
        
        # Add time windows for depot
        depot_idx = self.data_model['depot']
        time_dimension.CumulVar(self.routing.Start(0)).SetRange(0, 0)
        time_dimension.CumulVar(self.routing.End(0)).SetRange(0, max_route_time)
    
    def add_demand_fulfillment_constraint(self):
        """Ensure all stops with demand are visited"""
        for node in range(len(self.data_model['demands'])):
            if self.data_model['demands'][node] > 0 and node != self.data_model['depot']:
                # Force node to be visited if it has demand
                self.routing.SetAllowedVehiclesForIndex([i for i in range(self.data_model['num_vehicles'])], node)
    
    def validate_solution_constraints(self, solution):
        """Validate that solution meets all constraints"""
        violations = []
        
        for vehicle_id in range(self.data_model['num_vehicles']):
            index = self.routing.Start(vehicle_id)
            route_load = 0
            route_time = 0
            
            while not self.routing.IsEnd(index):
                node_index = self.manager.IndexToNode(index)
                route_load += self.data_model['demands'][node_index]
                
                previous_index = index
                index = solution.Value(self.routing.NextVar(index))
                route_time += self.routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
            # Check capacity constraint
            if route_load > self.data_model['vehicle_capacities'][vehicle_id]:
                violations.append(f"Vehicle {vehicle_id} exceeds capacity: {route_load} > {self.data_model['vehicle_capacities'][vehicle_id]}")
            
            # Check time constraint (if applicable)
            if route_time > 120:  # 2 hours max
                violations.append(f"Vehicle {vehicle_id} exceeds time limit: {route_time} > 120 minutes")
        
        return violations
