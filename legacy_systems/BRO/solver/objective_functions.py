"""
Objective Functions Module
Person 1: VRP Solver Core Developer

Defines optimization objectives for the CVRP problem
"""

from ortools.constraint_solver import routing_enums_pb2


class ObjectiveManager:
    def __init__(self, routing, manager, data_model):
        self.routing = routing
        self.manager = manager
        self.data_model = data_model
    
    def set_minimize_total_time(self, time_callback_index):
        """Set objective to minimize total travel time"""
        self.routing.SetArcCostEvaluatorOfAllVehicles(time_callback_index)
    
    def set_minimize_total_distance(self, distance_callback_index):
        """Set objective to minimize total distance (if distance matrix available)"""
        self.routing.SetArcCostEvaluatorOfAllVehicles(distance_callback_index)
    
    def set_minimize_vehicles_used(self):
        """Add penalty for using additional vehicles"""
        # Add fixed cost for using each vehicle
        for vehicle_id in range(self.data_model['num_vehicles']):
            self.routing.SetFixedCostOfVehicle(1000, vehicle_id)  # High fixed cost
    
    def set_balanced_routes_objective(self, time_callback_index):
        """Set objective to balance route times while minimizing total time"""
        self.routing.SetArcCostEvaluatorOfAllVehicles(time_callback_index)
        
        # Add penalty for unbalanced routes
        time_dimension = self.routing.GetDimensionOrDie('Time')
        
        # Encourage similar route durations
        for vehicle_id in range(self.data_model['num_vehicles']):
            end_var = time_dimension.CumulVar(self.routing.End(vehicle_id))
            # Add soft constraint to keep routes around average time
            target_time = 60  # Target 60 minutes per route
            self.routing.AddSoftConstraint(
                end_var <= target_time + 20,  # Allow 20 min deviation
                10000  # Penalty for exceeding target
            )
    
    def get_search_parameters(self, time_limit_seconds=30):
        """Get optimized search parameters"""
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        
        # First solution strategy
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        
        # Local search metaheuristic
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        
        # Time limit
        search_parameters.time_limit.FromSeconds(time_limit_seconds)
        
        # Solution limit
        search_parameters.solution_limit = 100
        
        return search_parameters
    
    def calculate_solution_quality(self, solution):
        """Calculate quality metrics for the solution"""
        total_time = 0
        total_load = 0
        route_times = []
        route_loads = []
        
        for vehicle_id in range(self.data_model['num_vehicles']):
            index = self.routing.Start(vehicle_id)
            route_time = 0
            route_load = 0
            
            while not self.routing.IsEnd(index):
                node_index = self.manager.IndexToNode(index)
                route_load += self.data_model['demands'][node_index]
                
                previous_index = index
                index = solution.Value(self.routing.NextVar(index))
                route_time += self.routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
            if route_time > 0:  # Only count active routes
                total_time += route_time
                total_load += route_load
                route_times.append(route_time)
                route_loads.append(route_load)
        
        # Calculate balance metrics
        avg_time = sum(route_times) / len(route_times) if route_times else 0
        time_variance = sum((t - avg_time) ** 2 for t in route_times) / len(route_times) if route_times else 0
        
        avg_load = sum(route_loads) / len(route_loads) if route_loads else 0
        load_variance = sum((l - avg_load) ** 2 for l in route_loads) / len(route_loads) if route_loads else 0
        
        return {
            'total_time': total_time,
            'total_load': total_load,
            'active_routes': len(route_times),
            'average_route_time': avg_time,
            'time_balance_score': 1 / (1 + time_variance),  # Higher is better
            'average_route_load': avg_load,
            'load_balance_score': 1 / (1 + load_variance),  # Higher is better
            'overall_efficiency': total_load / total_time if total_time > 0 else 0
        }
