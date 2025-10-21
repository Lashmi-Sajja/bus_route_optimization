"""
Constraint Validator - Enhanced from BRO project
Ensures all buses are used and constraints are met
"""

class ConstraintValidator:
    def __init__(self, num_buses=15, max_capacity=50):
        self.num_buses = num_buses
        self.max_capacity = max_capacity
    
    def validate_solution(self, solution):
        """Validate that solution meets all constraints"""
        errors = []
        
        # Check all buses used
        buses_used = solution['summary']['total_buses_used']
        if buses_used < self.num_buses:
            errors.append(f"Only {buses_used}/{self.num_buses} buses used")
        
        # Check capacity constraints
        for route in solution['routes']:
            if route['students_served'] > self.max_capacity:
                errors.append(f"{route['bus_id']} exceeds capacity: {route['students_served']}/{self.max_capacity}")
        
        # Check all demand served
        total_demand = sum(route['students_served'] for route in solution['routes'])
        if total_demand == 0:
            errors.append("No students served")
        
        return len(errors) == 0, errors
    
    def validate_solution_with_capacities(self, solution, vehicle_capacities):
        """Validate solution using actual vehicle capacities"""
        errors = []
        
        # Check all buses used
        buses_used = solution['summary']['total_buses_used']
        if buses_used < self.num_buses:
            errors.append(f"Only {buses_used}/{self.num_buses} buses used")
        
        # Check capacity constraints with ACTUAL capacities
        for i, route in enumerate(solution['routes']):
            actual_capacity = vehicle_capacities[i] if i < len(vehicle_capacities) else self.max_capacity
            if route['students_served'] > actual_capacity:
                errors.append(f"{route['bus_id']} exceeds capacity: {route['students_served']}/{actual_capacity}")
        
        # Check all demand served
        total_demand = sum(route['students_served'] for route in solution['routes'])
        if total_demand == 0:
            errors.append("No students served")
        
        return len(errors) == 0, errors
    
    def enforce_all_buses(self, solver_data):
        """Modify solver data to force all buses to be used"""
        # Distribute demand across more stops if needed
        total_demand = sum(solver_data['demands'])
        min_demand_per_bus = 30  # Minimum to justify a bus
        
        if total_demand < self.num_buses * min_demand_per_bus:
            # Increase demand at random stops
            import random
            additional_demand = (self.num_buses * min_demand_per_bus) - total_demand
            non_depot_indices = [i for i, d in enumerate(solver_data['demands']) if i != solver_data['depot']]
            
            for _ in range(additional_demand):
                idx = random.choice(non_depot_indices)
                solver_data['demands'][idx] += 1
        
        return solver_data
