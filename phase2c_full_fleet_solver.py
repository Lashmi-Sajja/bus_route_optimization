from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import pandas as pd
import json
import numpy as np

class FullFleetVRPSolver:
    def __init__(self):
        print("PHASE 2C: FULL FLEET VRP SOLVER (15 BUSES)")
        print("=" * 50)
        
        # Load original datasets from data_foundation
        self.students_df = pd.read_csv('data_foundation/student_data.csv')
        self.edges_df = pd.read_csv('data_foundation/filtered_edge_costs.csv')
        
        with open('data_foundation/vrp_routes.json', 'r') as f:
            self.routes_data = json.load(f)
        
        print(f"Loaded: {len(self.students_df)} students, {len(self.edges_df)} edges, {len(self.routes_data)} routes")
        
    def prepare_vrp_data(self):
        """Prepare VRP data using original datasets"""
        print("\n1. PREPARING VRP DATA:")
        
        # Get all unique locations from routes
        all_locations = set()
        for route in self.routes_data:
            all_locations.update(route['locations'])
        self.locations = sorted(list(all_locations))
        
        # Create location to index mapping
        self.loc_to_idx = {loc: i for i, loc in enumerate(self.locations)}
        n = len(self.locations)
        
        # Initialize matrices
        self.time_matrix = np.full((n, n), 8.0)  # Default 8 minutes
        self.distance_matrix = np.full((n, n), 2.0)  # Default 2 km
        
        # Fill matrices with actual edge data
        for _, edge in self.edges_df.iterrows():
            loc1, loc2 = edge['node1_name'], edge['node2_name']
            if loc1 in self.loc_to_idx and loc2 in self.loc_to_idx:
                i, j = self.loc_to_idx[loc1], self.loc_to_idx[loc2]
                time = edge['travel_time_minutes']
                dist = edge['distance_km']
                
                self.time_matrix[i][j] = time
                self.time_matrix[j][i] = time
                self.distance_matrix[i][j] = dist
                self.distance_matrix[j][i] = dist
        
        # Set diagonal to 0
        np.fill_diagonal(self.time_matrix, 0)
        np.fill_diagonal(self.distance_matrix, 0)
        
        # Create student demand per location
        self.demand = np.zeros(n)
        student_counts = self.students_df['halt'].value_counts().to_dict()
        
        for i, loc in enumerate(self.locations):
            # Exact match first
            if loc in student_counts:
                self.demand[i] = student_counts[loc]
            else:
                # Fuzzy match
                for halt, count in student_counts.items():
                    if loc.upper() in halt.upper() or halt.upper() in loc.upper():
                        self.demand[i] += count
        
        # Find depot (College Campus)
        depot_idx = 0
        for i, loc in enumerate(self.locations):
            if 'COLLEGE' in loc.upper() and 'CAMPUS' in loc.upper():
                depot_idx = i
                break
        
        # Create VRP data structure
        self.vrp_data = {
            'time_matrix': (self.time_matrix * 60).astype(int).tolist(),  # Convert to seconds
            'demands': self.demand.astype(int).tolist(),
            'vehicle_capacities': [40] * 15,  # 15 buses, 40 students each
            'num_vehicles': 15,
            'depot': depot_idx,
            'locations': self.locations,
            'max_route_time': 90 * 60,  # 90 minutes in seconds
        }
        
        print(f"   Created {n}x{n} matrices")
        print(f"   Total students: {int(self.demand.sum())}")
        print(f"   Depot: {self.locations[depot_idx]} (index {depot_idx})")
        print(f"   Fleet: 15 buses, 40 capacity each")
        
        return self.vrp_data
    
    def solve_full_fleet_vrp(self):
        """Solve VRP using all 15 buses"""
        print("\n2. SOLVING VRP WITH 15 BUSES:")
        
        data = self.vrp_data
        
        # Create routing manager and model
        manager = pywrapcp.RoutingIndexManager(
            len(data['time_matrix']),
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
        
        # Add capacity constraints
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # No slack
            data['vehicle_capacities'],
            True,  # Start cumul to zero
            'Capacity'
        )
        
        # Add time constraints
        routing.AddDimension(
            transit_callback_index,
            30 * 60,  # 30 minutes slack
            data['max_route_time'],  # 90 minutes max
            False,
            'Time'
        )
        
        # Encourage using all vehicles
        for vehicle in range(data['num_vehicles']):
            routing.SetFixedCostOfVehicle(1000, vehicle)  # Small fixed cost per vehicle
        
        # Search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PARALLEL_CHEAPEST_INSERTION
        )
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        search_parameters.time_limit.FromSeconds(300)  # 5 minutes
        
        print("   Solving with all 15 buses...")
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            print("   ✅ Solution found!")
            return self.process_full_solution(data, manager, routing, solution)
        else:
            print("   ❌ No solution found with current constraints")
            return None
    
    def process_full_solution(self, data, manager, routing, solution):
        """Process solution using all buses"""
        print("\n3. PROCESSING FULL FLEET SOLUTION:")
        
        routes = []
        total_time = 0
        total_students = 0
        vehicles_used = 0
        
        for vehicle_id in range(data['num_vehicles']):
            index = routing.Start(vehicle_id)
            route_stops = []
            route_time = 0
            route_students = 0
            
            # Collect route stops
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                location = data['locations'][node_index]
                demand = data['demands'][node_index]
                
                route_stops.append({
                    'location': location,
                    'students': demand,
                    'index': node_index
                })
                
                route_students += demand
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
            # Add final depot
            final_node = manager.IndexToNode(index)
            route_stops.append({
                'location': data['locations'][final_node],
                'students': 0,
                'index': final_node
            })
            
            # Only include routes with actual stops (more than depot start/end)
            if len(route_stops) > 2 or route_students > 0:
                routes.append({
                    'bus_id': vehicle_id + 1,
                    'stops': route_stops,
                    'total_time_minutes': route_time / 60,
                    'total_students': route_students,
                    'num_stops': len([s for s in route_stops if s['students'] > 0]),
                    'meets_time_constraint': route_time / 60 <= 90,
                    'meets_capacity_constraint': route_students <= 40
                })
                
                total_time += route_time
                total_students += route_students
                vehicles_used += 1
        
        # Create solution summary
        solution_data = {
            'routes': routes,
            'summary': {
                'vehicles_used': vehicles_used,
                'total_students_served': total_students,
                'total_time_minutes': total_time / 60,
                'avg_route_time': (total_time / 60) / vehicles_used if vehicles_used > 0 else 0,
                'time_constraint_violations': sum(1 for r in routes if not r['meets_time_constraint']),
                'capacity_constraint_violations': sum(1 for r in routes if not r['meets_capacity_constraint'])
            }
        }
        
        # Save solution
        with open('full_fleet_vrp_solution.json', 'w') as f:
            json.dump(solution_data, f, indent=2)
        
        # Create route summary CSV
        route_summary = []
        for route in routes:
            route_summary.append({
                'Bus_ID': route['bus_id'],
                'Stops': route['num_stops'],
                'Students': route['total_students'],
                'Time_Minutes': round(route['total_time_minutes'], 1),
                'Time_OK': route['meets_time_constraint'],
                'Capacity_OK': route['meets_capacity_constraint']
            })
        
        summary_df = pd.DataFrame(route_summary)
        summary_df.to_csv('full_fleet_route_summary.csv', index=False)
        
        print(f"   ✅ Used {vehicles_used}/15 buses")
        print(f"   ✅ Served {total_students} students")
        print(f"   ✅ Average route time: {(total_time/60)/vehicles_used:.1f} minutes")
        print(f"   ✅ Time violations: {solution_data['summary']['time_constraint_violations']}")
        print(f"   ✅ Capacity violations: {solution_data['summary']['capacity_constraint_violations']}")
        
        return solution_data
    
    def display_results(self, solution_data):
        """Display final results"""
        print("\n" + "="*60)
        print("FULL FLEET VRP OPTIMIZATION RESULTS")
        print("="*60)
        
        summary = solution_data['summary']
        print(f"\n📊 FLEET UTILIZATION:")
        print(f"   Buses used: {summary['vehicles_used']}/15")
        print(f"   Students served: {summary['total_students_served']}")
        print(f"   Average route time: {summary['avg_route_time']:.1f} minutes")
        print(f"   Time constraint violations: {summary['time_constraint_violations']}")
        print(f"   Capacity violations: {summary['capacity_constraint_violations']}")
        
        print(f"\n🚌 ROUTE DETAILS:")
        for route in solution_data['routes'][:10]:  # Show first 10 routes
            status = "✅" if route['meets_time_constraint'] and route['meets_capacity_constraint'] else "⚠️"
            print(f"   {status} Bus {route['bus_id']}: {route['num_stops']} stops, {route['total_students']} students, {route['total_time_minutes']:.1f}min")
        
        if len(solution_data['routes']) > 10:
            print(f"   ... and {len(solution_data['routes'])-10} more routes")
        
        print(f"\n✅ Solution saved to full_fleet_vrp_solution.json")
        print(f"✅ Route summary saved to full_fleet_route_summary.csv")

# Run full fleet solver
solver = FullFleetVRPSolver()
vrp_data = solver.prepare_vrp_data()
solution = solver.solve_full_fleet_vrp()
if solution:
    solver.display_results(solution)
