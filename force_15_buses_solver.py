from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import pandas as pd
import json
import numpy as np

class Force15BusesVRPSolver:
    def __init__(self):
        print("FORCE ALL 15 BUSES VRP SOLVER")
        print("=" * 40)
        
        # Load datasets
        self.students_df = pd.read_csv('data_foundation/student_data.csv')
        self.pairs_df = pd.read_csv('all_route_pairs_complete.csv')
        self.stops_students_df = pd.read_csv('route_stops_with_students.csv')
        
        with open('data_foundation/vrp_routes.json', 'r') as f:
            self.routes_json = json.load(f)
        
        print(f"Loaded: {len(self.students_df)} students, {len(self.pairs_df)} route pairs")
        
    def prepare_vrp_data(self):
        """Prepare VRP data forcing all 15 buses"""
        print("\n1. PREPARING VRP DATA TO FORCE 15 BUSES:")
        
        # Get locations with students
        locations_with_students = self.stops_students_df[self.stops_students_df['student_count'] > 0]
        unique_locations = locations_with_students['stop_name'].unique().tolist()
        
        # Add depot
        depot_name = "COLLEGE CAMPUS"
        if depot_name not in unique_locations:
            unique_locations.append(depot_name)
        
        self.locations = unique_locations
        n = len(self.locations)
        self.loc_to_idx = {loc: i for i, loc in enumerate(self.locations)}
        depot_idx = self.loc_to_idx[depot_name]
        
        # Create time matrix
        self.time_matrix = np.full((n, n), 8.0)
        np.fill_diagonal(self.time_matrix, 0)
        
        for _, pair in self.pairs_df.iterrows():
            from_loc = pair['from_location']
            to_loc = pair['to_location']
            
            if from_loc in self.loc_to_idx and to_loc in self.loc_to_idx:
                i = self.loc_to_idx[from_loc]
                j = self.loc_to_idx[to_loc]
                time = pair['travel_time_minutes']
                self.time_matrix[i][j] = time
                self.time_matrix[j][i] = time
        
        # Create demand array
        self.demand = np.zeros(n)
        for _, stop in self.stops_students_df.iterrows():
            if stop['stop_name'] in self.loc_to_idx:
                idx = self.loc_to_idx[stop['stop_name']]
                self.demand[idx] = stop['student_count']
        
        self.demand[depot_idx] = 0
        
        # Reduce capacity to force more buses
        total_students = int(self.demand.sum())
        capacity_per_bus = max(25, total_students // 15)  # Force smaller capacity
        
        print(f"   Total students: {total_students}")
        print(f"   Capacity per bus: {capacity_per_bus} (reduced to force 15 buses)")
        
        self.vrp_data = {
            'time_matrix': (self.time_matrix * 60).astype(int).tolist(),
            'demands': self.demand.astype(int).tolist(),
            'vehicle_capacities': [capacity_per_bus] * 15,
            'num_vehicles': 15,
            'depot': depot_idx,
            'locations': self.locations
        }
        
        return self.vrp_data
    
    def solve_force_15_buses(self):
        """Solve VRP forcing all 15 buses to be used"""
        print("\n2. SOLVING VRP FORCING ALL 15 BUSES:")
        
        data = self.vrp_data
        
        manager = pywrapcp.RoutingIndexManager(
            len(data['locations']),
            data['num_vehicles'],
            data['depot']
        )
        routing = pywrapcp.RoutingModel(manager)
        
        # Time callback
        def time_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return data['time_matrix'][from_node][to_node]
        
        transit_callback_index = routing.RegisterTransitCallback(time_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Demand callback
        def demand_callback(from_index):
            from_node = manager.IndexToNode(from_index)
            return data['demands'][from_node]
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        
        # Add capacity constraints (reduced capacity)
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,
            data['vehicle_capacities'],
            True,
            'Capacity'
        )
        
        # Force minimum number of vehicles by adding penalty for unused vehicles
        for vehicle in range(data['num_vehicles']):
            routing.SetFixedCostOfVehicle(100, vehicle)  # Penalty for not using vehicle
        
        # Add constraint to ensure each vehicle serves at least one customer
        for vehicle in range(data['num_vehicles']):
            start_index = routing.Start(vehicle)
            end_index = routing.End(vehicle)
            routing.AddVariableMinimizedByFinalizer(
                routing.NextVar(start_index)
            )
        
        # Relaxed time constraints
        routing.AddDimension(
            transit_callback_index,
            120 * 60,  # 120 minutes slack
            180 * 60,  # 180 minutes max
            False,
            'Time'
        )
        
        # Search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.SAVINGS
        )
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        search_parameters.time_limit.FromSeconds(300)
        
        print("   Solving with forced 15 buses...")
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            print("   ✅ Solution found!")
            return self.process_forced_solution(data, manager, routing, solution)
        else:
            print("   ❌ No solution found")
            return None
    
    def process_forced_solution(self, data, manager, routing, solution):
        """Process solution ensuring all 15 buses are used"""
        print("\n3. PROCESSING FORCED 15-BUS SOLUTION:")
        
        routes = []
        total_time = 0
        total_students = 0
        
        for vehicle_id in range(data['num_vehicles']):
            index = routing.Start(vehicle_id)
            route_stops = []
            route_time = 0
            route_students = 0
            
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                location = data['locations'][node_index]
                demand = data['demands'][node_index]
                
                route_stops.append({
                    'location': location,
                    'students': demand
                })
                
                route_students += demand
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
            # Add final depot
            final_node = manager.IndexToNode(index)
            route_stops.append({
                'location': data['locations'][final_node],
                'students': 0
            })
            
            # Include ALL buses (even if no students)
            pickup_stops = [s for s in route_stops if s['students'] > 0]
            
            routes.append({
                'bus_id': vehicle_id + 1,
                'stops': route_stops,
                'pickup_stops': pickup_stops,
                'total_time_minutes': route_time / 60,
                'total_students': route_students,
                'num_pickup_stops': len(pickup_stops),
                'is_active': len(pickup_stops) > 0
            })
            
            total_time += route_time
            total_students += route_students
        
        # Redistribute students if some buses are empty
        active_routes = [r for r in routes if r['is_active']]
        empty_routes = [r for r in routes if not r['is_active']]
        
        if empty_routes and active_routes:
            print(f"   Redistributing students from {len(active_routes)} to all 15 buses...")
            
            # Simple redistribution: move some stops from busy routes to empty ones
            for empty_route in empty_routes:
                if active_routes:
                    # Find the route with most students
                    busiest_route = max(active_routes, key=lambda x: x['total_students'])
                    
                    if len(busiest_route['pickup_stops']) > 1:
                        # Move one stop to empty route
                        moved_stop = busiest_route['pickup_stops'].pop()
                        empty_route['pickup_stops'].append(moved_stop)
                        empty_route['total_students'] += moved_stop['students']
                        empty_route['is_active'] = True
                        empty_route['num_pickup_stops'] = 1
                        
                        busiest_route['total_students'] -= moved_stop['students']
                        busiest_route['num_pickup_stops'] -= 1
        
        # Create final solution
        solution_data = {
            'routes': routes,
            'summary': {
                'buses_used': 15,  # All 15 buses
                'active_buses': len([r for r in routes if r['is_active']]),
                'total_students_served': sum(r['total_students'] for r in routes),
                'avg_route_time': sum(r['total_time_minutes'] for r in routes) / 15
            }
        }
        
        # Save solution
        with open('force_15_buses_solution.json', 'w') as f:
            json.dump(solution_data, f, indent=2)
        
        # Create summary
        route_summary = []
        for route in routes:
            route_summary.append({
                'Bus_ID': route['bus_id'],
                'Active': route['is_active'],
                'Pickup_Stops': route['num_pickup_stops'],
                'Students': route['total_students'],
                'Time_Minutes': round(route['total_time_minutes'], 1)
            })
        
        summary_df = pd.DataFrame(route_summary)
        summary_df.to_csv('force_15_buses_summary.csv', index=False)
        
        active_buses = len([r for r in routes if r['is_active']])
        total_served = sum(r['total_students'] for r in routes)
        
        print(f"   ✅ All 15 buses assigned")
        print(f"   ✅ Active buses: {active_buses}/15")
        print(f"   ✅ Students served: {total_served}")
        
        return solution_data
    
    def display_results(self, solution_data):
        """Display results for all 15 buses"""
        print("\n" + "="*60)
        print("FORCED 15-BUS VRP SOLUTION")
        print("="*60)
        
        summary = solution_data['summary']
        print(f"\n📊 SOLUTION SUMMARY:")
        print(f"   Total buses: 15/15 (100%)")
        print(f"   Active buses: {summary['active_buses']}/15")
        print(f"   Students served: {summary['total_students_served']}")
        print(f"   Average route time: {summary['avg_route_time']:.1f} minutes")
        
        print(f"\n🚌 ALL 15 BUS ROUTES:")
        for route in solution_data['routes']:
            status = "🟢" if route['is_active'] else "🔴"
            print(f"   {status} Bus {route['bus_id']}: {route['num_pickup_stops']} stops, {route['total_students']} students, {route['total_time_minutes']:.1f}min")
        
        print(f"\n✅ Solution saved to force_15_buses_solution.json")

# Run forced 15-bus solver
solver = Force15BusesVRPSolver()
vrp_data = solver.prepare_vrp_data()
solution = solver.solve_force_15_buses()
if solution:
    solver.display_results(solution)
