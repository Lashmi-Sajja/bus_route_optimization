"""Fast VRP Solver using pre-computed travel matrix"""
import numpy as np
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

class FastVRPSolver:
    def __init__(self, data):
        self.data = data
        self.MAX_ROUTE_TIME = 90 * 60  # 90 minutes in seconds
        
    def solve(self):
        """Solve VRP using pre-computed travel matrix"""
        print("🔄 Solving VRP with pre-computed travel matrix...")
        
        # Use pre-computed time matrix
        time_matrix = self.data['time_matrix']
        
        # Create routing model
        manager = pywrapcp.RoutingIndexManager(
            len(self.data['stops']),
            self.data['num_vehicles'],
            self.data['depot']
        )
        
        routing = pywrapcp.RoutingModel(manager)
        
        # Time callback using pre-computed matrix
        def time_callback(from_index, to_index):
            try:
                from_node = manager.IndexToNode(from_index)
                to_node = manager.IndexToNode(to_index)
                
                # Get time from matrix and ensure it's a reasonable integer
                time_value = time_matrix[from_node][to_node]
                
                # Handle different possible formats
                if isinstance(time_value, (list, tuple)):
                    time_value = time_value[0] if time_value else 60
                
                # Convert to float and handle edge cases
                time_minutes = float(time_value)
                if time_minutes <= 0 or time_minutes > 300:  # Cap at 5 hours
                    time_minutes = 60  # Default 1 hour
                
                # Convert to seconds and ensure integer in valid range
                time_seconds = int(time_minutes * 60)
                
                # Clamp to OR-Tools safe range
                return max(1, min(time_seconds, 86400))  # 1 second to 24 hours
                
            except Exception as e:
                print(f"Warning: Error in time_callback({from_index}, {to_index}): {e}")
                return 3600  # Default 1 hour in seconds
        
        time_callback_index = routing.RegisterTransitCallback(time_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(time_callback_index)
        
        # Add 90-minute time constraint
        routing.AddDimension(
            time_callback_index,
            0,  # no slack
            self.MAX_ROUTE_TIME,  # 90 minutes maximum
            True,  # start cumul to zero
            'Time'
        )
        
        # Get time dimension for route time validation
        time_dimension = routing.GetDimensionOrDie('Time')
        
        # Capacity constraint
        def demand_callback(from_index):
            from_node = manager.IndexToNode(from_index)
            return self.data['demands'][from_node]
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,
            self.data['vehicle_capacities'],
            True,
            'Capacity'
        )
        
        # Enhanced search parameters for quality
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        search_parameters.time_limit.seconds = 300  # 5 minutes for good quality
        
        print("⏱️  Optimizing routes (up to 5 minutes)...")
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            return self._extract_solution(solution, manager, routing, time_dimension)
        return None
    
    def _extract_solution(self, solution, manager, routing, time_dimension):
        """Extract solution with route time validation"""
        routes = []
        total_time = 0
        
        for vehicle_id in range(self.data['num_vehicles']):
            index = routing.Start(vehicle_id)
            route_stops = []
            route_load = 0
            
            # Get route time from time dimension
            route_time_var = time_dimension.CumulVar(index)
            route_start_time = solution.Min(route_time_var)
            
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                stop_name = self.data['stops'][node_index]
                students = self.data['demands'][node_index]
                
                route_stops.append({
                    'stop': stop_name,
                    'students': students
                })
                route_load += students
                
                index = solution.Value(routing.NextVar(index))
            
            # Get final route time
            route_time_var = time_dimension.CumulVar(index)
            route_end_time = solution.Min(route_time_var)
            route_time_seconds = route_end_time - route_start_time
            route_time_minutes = route_time_seconds / 60
            
            if len(route_stops) > 1 and route_load > 0:  # Valid route
                bus_capacity = self.data['vehicle_capacities'][vehicle_id]
                
                # Check 90-minute constraint
                time_status = "✅" if route_time_minutes <= 90 else "❌"
                
                routes.append({
                    'bus_id': f'Route_{vehicle_id + 1}',
                    'stops': route_stops,
                    'total_time_minutes': route_time_minutes,
                    'students_served': route_load,
                    'capacity_utilization': route_load / bus_capacity,
                    'bus_capacity': bus_capacity,
                    'time_constraint_status': time_status,
                    'exceeds_90_min': route_time_minutes > 90
                })
                total_time += route_time_minutes
        
        # Calculate summary statistics
        total_students = sum(r['students_served'] for r in routes)
        avg_capacity = np.mean([r['capacity_utilization'] for r in routes]) if routes else 0
        routes_within_limit = sum(1 for r in routes if not r['exceeds_90_min'])
        routes_exceeding_limit = len(routes) - routes_within_limit
        
        return {
            'routes': routes,
            'summary': {
                'total_buses_used': len(routes),
                'total_time_minutes': total_time,
                'total_students_served': total_students,
                'average_capacity_utilization': avg_capacity,
                'routes_within_90min': routes_within_limit,
                'routes_exceeding_90min': routes_exceeding_limit,
                'constraint_compliance': routes_exceeding_limit == 0
            }
        }
