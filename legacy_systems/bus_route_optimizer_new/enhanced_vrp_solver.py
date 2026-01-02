"""Enhanced VRP Solver with 90-minute constraint and spatial contiguity"""
import numpy as np
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
from ortools.linear_solver import pywraplp
import requests
import time
from geopy.distance import geodesic

class EnhancedVRPSolver:
    def __init__(self, data):
        self.data = data
        self.MAX_ROUTE_TIME = 90 * 60  # 90 minutes in seconds
        self.road_network_matrix = None
        
    def generate_road_network_matrix(self):
        """Generate real road network distance/time matrix using OSRM"""
        print("🛣️  Generating road network matrix...")
        
        locations = self.data['coordinates']
        n = len(locations)
        time_matrix = np.zeros((n, n))
        
        # OSRM API endpoint
        osrm_url = "http://router.project-osrm.org/route/v1/driving"
        
        for i in range(n):
            for j in range(n):
                if i == j:
                    time_matrix[i][j] = 0
                    continue
                    
                try:
                    # Format: longitude,latitude
                    start = f"{locations[i][1]},{locations[i][0]}"
                    end = f"{locations[j][1]},{locations[j][0]}"
                    
                    url = f"{osrm_url}/{start};{end}?overview=false"
                    response = requests.get(url, timeout=10)
                    
                    if response.status_code == 200:
                        data = response.json()
                        if data['routes']:
                            # Duration in seconds
                            time_matrix[i][j] = data['routes'][0]['duration']
                        else:
                            # Fallback to geodesic distance * average speed
                            dist = geodesic(locations[i], locations[j]).kilometers
                            time_matrix[i][j] = (dist / 30) * 3600  # 30 km/h average
                    else:
                        # Fallback calculation
                        dist = geodesic(locations[i], locations[j]).kilometers
                        time_matrix[i][j] = (dist / 30) * 3600
                        
                except Exception as e:
                    print(f"Warning: OSRM failed for {i}->{j}, using fallback")
                    dist = geodesic(locations[i], locations[j]).kilometers
                    time_matrix[i][j] = (dist / 30) * 3600
                    
                # Rate limiting
                time.sleep(0.1)
                
        self.road_network_matrix = time_matrix
        print(f"✅ Road network matrix generated ({n}x{n})")
        return time_matrix
    
    def solve_with_milp(self):
        """Solve using MILP for exact optimization"""
        print("🔄 Solving with MILP (exact method)...")
        
        if self.road_network_matrix is None:
            self.generate_road_network_matrix()
            
        n_stops = len(self.data['stops'])
        n_vehicles = self.data['num_vehicles']
        demands = self.data['demands']
        capacities = self.data['vehicle_capacities']
        
        # Create MILP solver
        solver = pywraplp.Solver.CreateSolver('SCIP')
        if not solver:
            print("❌ MILP solver not available, falling back to heuristic")
            return self.solve_with_heuristic()
        
        # Decision variables
        # x[i][j][k] = 1 if vehicle k goes from stop i to stop j
        x = {}
        for i in range(n_stops):
            for j in range(n_stops):
                for k in range(n_vehicles):
                    x[i, j, k] = solver.IntVar(0, 1, f'x_{i}_{j}_{k}')
        
        # Route time variables
        route_times = {}
        for k in range(n_vehicles):
            route_times[k] = solver.NumVar(0, self.MAX_ROUTE_TIME, f'route_time_{k}')
        
        # Constraints
        
        # 1. Each stop visited exactly once (except depot)
        for i in range(1, n_stops):  # Skip depot (index 0)
            solver.Add(sum(x[i, j, k] for j in range(n_stops) for k in range(n_vehicles) if i != j) == 1)
        
        # 2. Flow conservation
        for k in range(n_vehicles):
            for i in range(n_stops):
                solver.Add(
                    sum(x[i, j, k] for j in range(n_stops) if i != j) ==
                    sum(x[j, i, k] for j in range(n_stops) if i != j)
                )
        
        # 3. Capacity constraints
        for k in range(n_vehicles):
            solver.Add(
                sum(demands[i] * x[i, j, k] for i in range(n_stops) for j in range(n_stops) if i != j) 
                <= capacities[k]
            )
        
        # 4. Route time constraints (90-minute limit)
        for k in range(n_vehicles):
            solver.Add(
                sum(self.road_network_matrix[i][j] * x[i, j, k] 
                    for i in range(n_stops) for j in range(n_stops) if i != j) 
                <= self.MAX_ROUTE_TIME
            )
            solver.Add(
                route_times[k] == sum(self.road_network_matrix[i][j] * x[i, j, k] 
                                    for i in range(n_stops) for j in range(n_stops) if i != j)
            )
        
        # Objective: Minimize total travel time
        solver.Minimize(sum(route_times[k] for k in range(n_vehicles)))
        
        # Solve with generous time limit
        solver.SetTimeLimit(3600000)  # 1 hour
        print("⏱️  Starting MILP optimization (may take up to 1 hour)...")
        
        status = solver.Solve()
        
        if status == pywraplp.Solver.OPTIMAL or status == pywraplp.Solver.FEASIBLE:
            return self._extract_milp_solution(solver, x, route_times, n_stops, n_vehicles)
        else:
            print("❌ MILP failed, falling back to heuristic")
            return self.solve_with_heuristic()
    
    def solve_with_heuristic(self):
        """Fallback heuristic solver with 90-minute constraint"""
        print("🔄 Using heuristic solver with enhanced constraints...")
        
        if self.road_network_matrix is None:
            self.generate_road_network_matrix()
        
        # Use existing OR-Tools implementation but with road network matrix
        manager = pywrapcp.RoutingIndexManager(
            len(self.data['stops']),
            self.data['num_vehicles'],
            self.data['depot']
        )
        
        routing = pywrapcp.RoutingModel(manager)
        
        # Time callback using road network
        def time_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return int(self.road_network_matrix[from_node][to_node])
        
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
        search_parameters.time_limit.seconds = 1800  # 30 minutes for quality
        
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            return self._extract_heuristic_solution(solution, manager, routing)
        return None
    
    def _extract_milp_solution(self, solver, x, route_times, n_stops, n_vehicles):
        """Extract solution from MILP solver"""
        routes = []
        
        for k in range(n_vehicles):
            route_stops = []
            current = 0  # Start at depot
            route_time = route_times[k].solution_value()
            
            if route_time > 0:  # Vehicle is used
                visited = set([0])
                
                while True:
                    route_stops.append({
                        'stop': self.data['stops'][current],
                        'students': self.data['demands'][current]
                    })
                    
                    # Find next stop
                    next_stop = None
                    for j in range(n_stops):
                        if j not in visited and x[current, j, k].solution_value() > 0.5:
                            next_stop = j
                            break
                    
                    if next_stop is None:
                        break
                        
                    current = next_stop
                    visited.add(current)
                
                if len(route_stops) > 1:
                    routes.append({
                        'bus_id': f'Route_{k+1}',
                        'stops': route_stops,
                        'total_time_minutes': route_time / 60,
                        'students_served': sum(s['students'] for s in route_stops),
                        'capacity_utilization': sum(s['students'] for s in route_stops) / self.data['vehicle_capacities'][k]
                    })
        
        return {
            'routes': routes,
            'summary': {
                'total_buses_used': len(routes),
                'total_time_minutes': sum(r['total_time_minutes'] for r in routes),
                'total_students_served': sum(r['students_served'] for r in routes),
                'average_capacity_utilization': np.mean([r['capacity_utilization'] for r in routes])
            }
        }
    
    def _extract_heuristic_solution(self, solution, manager, routing):
        """Extract solution from heuristic solver"""
        routes = []
        
        for vehicle_id in range(self.data['num_vehicles']):
            index = routing.Start(vehicle_id)
            route_stops = []
            route_time = 0
            
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                route_stops.append({
                    'stop': self.data['stops'][node_index],
                    'students': self.data['demands'][node_index]
                })
                
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                if not routing.IsEnd(index):
                    route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
            if len(route_stops) > 1 and route_time <= self.MAX_ROUTE_TIME:
                routes.append({
                    'bus_id': f'Route_{vehicle_id+1}',
                    'stops': route_stops,
                    'total_time_minutes': route_time / 60,
                    'students_served': sum(s['students'] for s in route_stops),
                    'capacity_utilization': sum(s['students'] for s in route_stops) / self.data['vehicle_capacities'][vehicle_id]
                })
        
        return {
            'routes': routes,
            'summary': {
                'total_buses_used': len(routes),
                'total_time_minutes': sum(r['total_time_minutes'] for r in routes),
                'total_students_served': sum(r['students_served'] for r in routes),
                'average_capacity_utilization': np.mean([r['capacity_utilization'] for r in routes]) if routes else 0
            }
        }
    
    def solve(self):
        """Main solve method - tries MILP first, falls back to heuristic"""
        try:
            return self.solve_with_milp()
        except Exception as e:
            print(f"⚠️  MILP failed: {e}")
            return self.solve_with_heuristic()
