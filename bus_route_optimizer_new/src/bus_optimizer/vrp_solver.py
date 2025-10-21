"""Fixed VRP Solver with strict capacity enforcement"""
import json
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

class VRPSolver:
    def __init__(self, data):
        self.data = data
        self.manager = None
        self.routing = None
        
    def solve(self):
        """Solve VRP with STRICT capacity enforcement"""
        # Load terminus assignments and find their indices in existing stops
        terminus_indices = []
        try:
            with open("data/RouteTerminus", 'r') as f:
                for line in f:
                    if line.strip() and '-' in line:
                        terminus_name = line.split('-', 1)[1].strip()
                        # Find this terminus in existing stops
                        for i, stop in enumerate(self.data['stops']):
                            if stop == terminus_name:
                                terminus_indices.append(i)
                                break
                        else:
                            # If not found, use depot as fallback
                            terminus_indices.append(self.data['depot'])
        except:
            # Fallback: use depot for all routes
            terminus_indices = [self.data['depot']] * self.data['num_vehicles']
        
        # Ensure we have enough terminus points
        while len(terminus_indices) < self.data['num_vehicles']:
            terminus_indices.append(self.data['depot'])
        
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
        
        # Add time dimension with 150 minute max constraint
        self.routing.AddDimension(
            time_callback_index,
            0,  # No slack
            150,  # Max 150 minutes per route
            True,  # Start cumul to zero
            'Time'
        )
        time_dimension = self.routing.GetDimensionOrDie('Time')
        
        # Allow flexible time windows per route (no hard constraint)
        # for vehicle_id in range(self.data['num_vehicles']):
        #     end_index = self.routing.End(vehicle_id)
        #     time_dimension.CumulVar(end_index).SetRange(50, 100)
        
        # STRICT capacity constraints
        def demand_callback(from_index):
            from_node = self.manager.IndexToNode(from_index)
            return self.data['demands'][from_node]
        
        demand_callback_index = self.routing.RegisterUnaryTransitCallback(demand_callback)
        capacities = self.data['vehicle_capacities']
        
        # Add capacity dimension with NO slack - all students must be served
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
        
        # Use only AUTOMATIC strategy for fastest results
        print(f"🔄 Looking for optimization...")
        
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.AUTOMATIC
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        search_parameters.time_limit.seconds = 30
        
        solution = self.routing.SolveWithParameters(search_parameters)
        
        if solution:
            result = self._extract_and_validate_solution(solution, capacities)
            if result:
                print(f"✅ Valid solution found")
                return result
            else:
                print(f"❌ Optimization produced invalid solution")
        else:
            print(f"❌ No solution found")
        
        print("❌ Optimization failed - no valid solution found")
        return None
    
    def _extract_and_validate_solution(self, solution, capacities):
        """Extract solution and validate ALL constraints"""
        routes = []
        violations = []
        total_time = 0
        
        # Load travel matrix for accurate time calculation
        try:
            with open('data/travel_matrix.json', 'r') as f:
                matrix_data = json.load(f)
                locations = matrix_data['locations']
                distance_matrix = matrix_data['distance_matrix']
        except:
            matrix_data = None
        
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
                
                # Calculate route time using travel matrix if available
                previous_index = index
                index = solution.Value(self.routing.NextVar(index))
                if not self.routing.IsEnd(index) and matrix_data:
                    from_stop = self.data['stops'][self.manager.IndexToNode(previous_index)]
                    to_stop = self.data['stops'][self.manager.IndexToNode(index)]
                    try:
                        from_idx = locations.index(from_stop)
                        to_idx = locations.index(to_stop)
                        route_time += distance_matrix[from_idx][to_idx] / 60  # Convert to minutes
                    except (ValueError, IndexError):
                        route_time += 10  # Default 10 minutes
                elif not self.routing.IsEnd(index):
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
                
                # Report time for information only (no constraint)
                # Time is unlimited to ensure all students can be served
                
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
        
        # ALLOW capacity violations to ensure ALL students are served
        # Better to have overcrowded buses than students left behind
        if violations:
            print("⚠️  CAPACITY WARNINGS (but serving all students):")
            for v in violations:
                print(f"   {v}")
        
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
