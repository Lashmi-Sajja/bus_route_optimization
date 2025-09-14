from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import pandas as pd
import json
import numpy as np

class CorrectVRPSolver:
    def __init__(self):
        print("CORRECT VRP SOLVER - EXACTLY 15 BUSES")
        print("=" * 50)
        
        # Load the correct datasets
        self.students_df = pd.read_csv('data_foundation/student_data.csv')
        self.pairs_df = pd.read_csv('all_route_pairs_complete.csv')
        self.stops_students_df = pd.read_csv('route_stops_with_students.csv')
        
        with open('data_foundation/vrp_routes.json', 'r') as f:
            self.routes_json = json.load(f)
        
        print(f"Loaded: {len(self.students_df)} students, {len(self.pairs_df)} route pairs")
        print(f"Stops with students: {len(self.stops_students_df)}")
        
    def prepare_vrp_data(self):
        """Prepare VRP data from the correct datasets"""
        print("\n1. PREPARING VRP DATA FROM DATASETS:")
        
        # Get all unique locations from stops with students
        locations_with_students = self.stops_students_df[self.stops_students_df['student_count'] > 0]
        unique_locations = locations_with_students['stop_name'].unique().tolist()
        
        # Add depot (College Campus) if not present
        depot_name = "COLLEGE CAMPUS"
        if depot_name not in unique_locations:
            unique_locations.append(depot_name)
        
        self.locations = unique_locations
        n = len(self.locations)
        
        # Create location to index mapping
        self.loc_to_idx = {loc: i for i, loc in enumerate(self.locations)}
        depot_idx = self.loc_to_idx[depot_name]
        
        # Create time matrix from pairs data
        self.time_matrix = np.full((n, n), 8.0)  # Default 8 minutes
        np.fill_diagonal(self.time_matrix, 0)
        
        # Fill matrix with actual pair data
        for _, pair in self.pairs_df.iterrows():
            from_loc = pair['from_location']
            to_loc = pair['to_location']
            
            if from_loc in self.loc_to_idx and to_loc in self.loc_to_idx:
                i = self.loc_to_idx[from_loc]
                j = self.loc_to_idx[to_loc]
                time = pair['travel_time_minutes']
                
                self.time_matrix[i][j] = time
                self.time_matrix[j][i] = time
        
        # Create demand array from stops_students data
        self.demand = np.zeros(n)
        for _, stop in self.stops_students_df.iterrows():
            if stop['stop_name'] in self.loc_to_idx:
                idx = self.loc_to_idx[stop['stop_name']]
                self.demand[idx] = stop['student_count']
        
        # Ensure depot has 0 demand
        self.demand[depot_idx] = 0
        
        print(f"   Locations: {n}")
        print(f"   Total student demand: {int(self.demand.sum())}")
        print(f"   Depot: {depot_name} (index {depot_idx})")
        
        # Create VRP data structure
        self.vrp_data = {
            'time_matrix': (self.time_matrix * 60).astype(int).tolist(),  # Convert to seconds
            'demands': self.demand.astype(int).tolist(),
            'vehicle_capacities': [50] * 15,  # 15 buses, 50 students each
            'num_vehicles': 15,
            'depot': depot_idx,
            'locations': self.locations
        }
        
        return self.vrp_data
    
    def solve_vrp(self):
        """Solve VRP with exactly 15 buses"""
        print("\n2. SOLVING VRP WITH EXACTLY 15 BUSES:")
        
        data = self.vrp_data
        
        # Create routing manager and model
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
        
        # Add capacity constraints
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # No slack
            data['vehicle_capacities'],
            True,  # Start cumul to zero
            'Capacity'
        )
        
        # Add time constraints (relaxed to find solution)
        routing.AddDimension(
            transit_callback_index,
            60 * 60,  # 60 minutes slack
            120 * 60,  # 120 minutes max (relaxed)
            False,
            'Time'
        )
        
        # Search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        search_parameters.time_limit.FromSeconds(180)
        
        print("   Solving...")
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            print("   ✅ Solution found!")
            return self.process_solution(data, manager, routing, solution)
        else:
            print("   ❌ No solution found")
            return None
    
    def process_solution(self, data, manager, routing, solution):
        """Process the VRP solution"""
        print("\n3. PROCESSING SOLUTION:")
        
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
            
            # Only include routes with students
            pickup_stops = [s for s in route_stops if s['students'] > 0]
            if pickup_stops:
                routes.append({
                    'bus_id': vehicle_id + 1,
                    'stops': route_stops,
                    'pickup_stops': pickup_stops,
                    'total_time_minutes': route_time / 60,
                    'total_students': route_students,
                    'num_pickup_stops': len(pickup_stops)
                })
                
                total_time += route_time
                total_students += route_students
        
        # Create solution
        solution_data = {
            'routes': routes,
            'summary': {
                'buses_used': len(routes),
                'total_students_served': total_students,
                'total_time_minutes': total_time / 60,
                'avg_route_time': (total_time / 60) / len(routes) if routes else 0
            }
        }
        
        # Save solution
        with open('correct_vrp_solution.json', 'w') as f:
            json.dump(solution_data, f, indent=2)
        
        # Create summary
        route_summary = []
        for route in routes:
            route_summary.append({
                'Bus_ID': route['bus_id'],
                'Pickup_Stops': route['num_pickup_stops'],
                'Students': route['total_students'],
                'Time_Minutes': round(route['total_time_minutes'], 1)
            })
        
        summary_df = pd.DataFrame(route_summary)
        summary_df.to_csv('correct_route_summary.csv', index=False)
        
        print(f"   ✅ Used {len(routes)}/15 buses")
        print(f"   ✅ Served {total_students} students")
        print(f"   ✅ Average route time: {(total_time/60)/len(routes):.1f} minutes")
        
        return solution_data
    
    def display_results(self, solution_data):
        """Display results"""
        print("\n" + "="*60)
        print("CORRECT VRP SOLUTION - EXACTLY 15 BUSES")
        print("="*60)
        
        summary = solution_data['summary']
        print(f"\n📊 SOLUTION SUMMARY:")
        print(f"   Buses used: {summary['buses_used']}/15")
        print(f"   Students served: {summary['total_students_served']}")
        print(f"   Average route time: {summary['avg_route_time']:.1f} minutes")
        
        print(f"\n🚌 ROUTE DETAILS:")
        for route in solution_data['routes']:
            print(f"   Bus {route['bus_id']}: {route['num_pickup_stops']} stops, {route['total_students']} students, {route['total_time_minutes']:.1f}min")
            
            # Show pickup stops
            pickup_locations = [s['location'] for s in route['pickup_stops']]
            if len(pickup_locations) <= 5:
                print(f"      Stops: {' -> '.join(pickup_locations)}")
            else:
                print(f"      Stops: {' -> '.join(pickup_locations[:3])} ... {pickup_locations[-1]}")
        
        print(f"\n✅ Solution saved to correct_vrp_solution.json")

# Run correct VRP solver
solver = CorrectVRPSolver()
vrp_data = solver.prepare_vrp_data()
solution = solver.solve_vrp()
if solution:
    solver.display_results(solution)
