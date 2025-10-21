"""Fixed VRP Solver with strict capacity enforcement"""
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

class VRPSolver:
    def __init__(self, data):
        self.data = data
        self.manager = None
        self.routing = None
        
    def solve(self):
        """Solve VRP with STRICT capacity enforcement"""
        # Create routing manager
        terminus_indices = []
        for i, stop in enumerate(self.data['stops']):
            if stop.startswith("TERMINUS_"):
                terminus_indices.append(i)
        
        self.manager = pywrapcp.RoutingIndexManager(
            len(self.data['time_matrix']),
            self.data['num_vehicles'],
            [self.data['depot']] * self.data['num_vehicles'],
            terminus_indices[:self.data['num_vehicles']]
        )
        
        self.routing = pywrapcp.RoutingModel(self.manager)
        
        # Time callback
        def time_callback(from_index, to_index):
            from_node = self.manager.IndexToNode(from_index)
            to_node = self.manager.IndexToNode(to_index)
            return int(self.data['time_matrix'][from_node][to_node])
        
        time_callback_index = self.routing.RegisterTransitCallback(time_callback)
        self.routing.SetArcCostEvaluatorOfAllVehicles(time_callback_index)
        
        # Add time dimension with 50-90 minute constraints
        self.routing.AddDimension(
            time_callback_index,
            0,  # No slack
            90,  # Max 90 minutes per route
            True,  # Start cumul to zero
            'Time'
        )
        time_dimension = self.routing.GetDimensionOrDie('Time')
        
        # Enforce 50-90 minute time windows per route
        for vehicle_id in range(self.data['num_vehicles']):
            end_index = self.routing.End(vehicle_id)
            time_dimension.CumulVar(end_index).SetRange(50, 90)
        
        # STRICT capacity constraints
        def demand_callback(from_index):
            from_node = self.manager.IndexToNode(from_index)
            return self.data['demands'][from_node]
        
        demand_callback_index = self.routing.RegisterUnaryTransitCallback(demand_callback)
        capacities = self.data['vehicle_capacities']
        
        # Add capacity dimension with NO slack
        self.routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # No slack
            capacities,
            True,
            'Capacity'
        )
        
        # Enforce HARD capacity limits
        capacity_dimension = self.routing.GetDimensionOrDie('Capacity')
        for vehicle_id in range(self.data['num_vehicles']):
            end_index = self.routing.End(vehicle_id)
            # Set absolute maximum - cannot exceed
            capacity_dimension.CumulVar(end_index).SetMax(capacities[vehicle_id])
        
        # Try multiple strategies until we get a valid solution
        strategies = [
            routing_enums_pb2.FirstSolutionStrategy.PARALLEL_CHEAPEST_INSERTION,
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC,
            routing_enums_pb2.FirstSolutionStrategy.SAVINGS
        ]
        
        for i, strategy in enumerate(strategies):
            print(f"🔄 Attempt {i+1}: Trying {strategy}")
            
            search_parameters = pywrapcp.DefaultRoutingSearchParameters()
            search_parameters.first_solution_strategy = strategy
            search_parameters.local_search_metaheuristic = (
                routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
            )
            search_parameters.time_limit.seconds = 90
            
            solution = self.routing.SolveWithParameters(search_parameters)
            
            if solution:
                result = self._extract_and_validate_solution(solution, capacities)
                if result:
                    print(f"✅ Valid solution found with strategy {i+1}")
                    return result
                else:
                    print(f"❌ Strategy {i+1} produced invalid solution")
            else:
                print(f"❌ Strategy {i+1} found no solution")
        
        print("❌ All strategies failed - no valid solution found")
        return None
    
    def _extract_and_validate_solution(self, solution, capacities):
        """Extract solution and validate ALL constraints"""
        routes = []
        violations = []
        total_time = 0
        
        for vehicle_id in range(self.data['num_vehicles']):
            index = self.routing.Start(vehicle_id)
            route_stops = []
            route_load = 0
            route_time = 0
            
            while not self.routing.IsEnd(index):
                node_index = self.manager.IndexToNode(index)
                stop_name = self.data['stops'][node_index]
                students = self.data['demands'][node_index]
                
                route_stops.append({
                    'stop': stop_name,
                    'students': students
                })
                route_load += students
                
                # Calculate route time
                previous_index = index
                index = solution.Value(self.routing.NextVar(index))
                if not self.routing.IsEnd(index):
                    route_time += self.routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
            # Add terminus
            final_node = self.manager.IndexToNode(index)
            route_stops.append({
                'stop': self.data['stops'][final_node],
                'students': 0
            })
            
            if len(route_stops) > 2:
                bus_capacity = capacities[vehicle_id]
                
                # STRICT validation - reject if ANY violation
                if route_load > bus_capacity:
                    violations.append(f"Route_{vehicle_id + 1}: {route_load} > {bus_capacity}")
                
                # Validate time window (50-90 minutes)
                if route_time < 50 or route_time > 90:
                    violations.append(f"Route_{vehicle_id + 1}: {route_time}min outside 50-90min range")
                
                routes.append({
                    'bus_id': f'Route_{vehicle_id + 1}',
                    'stops': route_stops,
                    'total_time_minutes': route_time,
                    'students_served': route_load,
                    'capacity_utilization': route_load / bus_capacity,
                    'bus_capacity': bus_capacity,
                    'valid': route_load <= bus_capacity
                })
                total_time += route_time
        
        # REJECT solution if ANY violations exist
        if violations:
            print("❌ CAPACITY VIOLATIONS:")
            for v in violations:
                print(f"   {v}")
            return None
        
        # Calculate summary statistics
        total_students = sum(r['students_served'] for r in routes)
        total_capacity = sum(r['bus_capacity'] for r in routes)
        avg_capacity = total_students / total_capacity if total_capacity > 0 else 0
        
        print("✅ All capacity constraints satisfied")
        return {
            'routes': routes,
            'summary': {
                'total_buses_used': len(routes),
                'total_students_served': total_students,
                'total_time_minutes': total_time,
                'average_capacity_utilization': avg_capacity,
                'all_constraints_valid': True
            }
        }
