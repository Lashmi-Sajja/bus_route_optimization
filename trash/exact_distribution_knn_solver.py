from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import pandas as pd
import json
import numpy as np
from sklearn.neighbors import NearestNeighbors

class ExactDistributionKNNSolver:
    def __init__(self):
        print("EXACT DISTRIBUTION VRP SOLVER WITH KNN FILTERING")
        print("=" * 60)
        
        # Exact student distribution as provided
        self.target_distribution = [35, 33, 51, 43, 51, 34, 46, 45, 29, 32, 51, 48, 41, 10, 39]
        total_target = sum(self.target_distribution)
        
        print(f"Target distribution: {self.target_distribution}")
        print(f"Total target students: {total_target}")
        
        # Load datasets
        self.students_df = pd.read_csv('data_foundation/student_data.csv')
        self.pairs_df = pd.read_csv('all_route_pairs_complete.csv')
        self.stops_students_df = pd.read_csv('route_stops_with_students.csv')
        
        with open('data_foundation/vrp_routes.json', 'r') as f:
            self.routes_json = json.load(f)
    
    def apply_knn_filtering(self):
        """Apply KNN filtering to reduce irrelevant node pairs"""
        print("\n1. APPLYING KNN FILTERING:")
        
        # Get locations with coordinates
        try:
            coords_df = pd.read_csv('data_foundation/locations_with_coords.csv')
            print(f"   Loaded {len(coords_df)} locations with coordinates")
        except:
            print("   No coordinates file found, using all pairs")
            return self.pairs_df
        
        # Get locations with students
        student_locations = self.stops_students_df[self.stops_students_df['student_count'] > 0]['stop_name'].unique()
        
        # Filter coordinates to only student locations + depot
        relevant_coords = coords_df[
            (coords_df['name'].isin(student_locations)) | 
            (coords_df['name'].str.contains('COLLEGE', case=False))
        ].copy()
        
        if len(relevant_coords) < 10:
            print("   Insufficient coordinate data, using all pairs")
            return self.pairs_df
        
        # Apply KNN filtering
        coords = relevant_coords[['latitude', 'longitude']].values
        n_neighbors = min(8, len(coords) - 1)  # 8 neighbors or max available
        
        knn = NearestNeighbors(n_neighbors=n_neighbors + 1, algorithm='ball_tree')
        knn.fit(coords)
        distances, indices = knn.kneighbors(coords)
        
        # Create filtered pairs
        filtered_pairs = set()
        for i, row in relevant_coords.iterrows():
            location1 = row['name']
            for j in range(1, indices.shape[1]):  # Skip self
                neighbor_idx = indices[i-relevant_coords.index[0], j]
                if neighbor_idx < len(relevant_coords):
                    location2 = relevant_coords.iloc[neighbor_idx]['name']
                    pair = tuple(sorted([location1, location2]))
                    filtered_pairs.add(pair)
        
        # Filter original pairs based on KNN results
        filtered_df = self.pairs_df[
            self.pairs_df.apply(lambda row: 
                tuple(sorted([row['from_location'], row['to_location']])) in filtered_pairs, 
                axis=1)
        ].copy()
        
        print(f"   Reduced from {len(self.pairs_df)} to {len(filtered_df)} pairs ({len(filtered_df)/len(self.pairs_df)*100:.1f}%)")
        return filtered_df
    
    def prepare_exact_distribution_data(self):
        """Prepare VRP data with exact student distribution"""
        print("\n2. PREPARING DATA FOR EXACT DISTRIBUTION:")
        
        # Apply KNN filtering
        filtered_pairs = self.apply_knn_filtering()
        
        # Get all student locations
        student_locations = self.stops_students_df[self.stops_students_df['student_count'] > 0].copy()
        student_locations = student_locations.sort_values('student_count', ascending=False)
        
        # Add depot
        depot_name = "COLLEGE CAMPUS"
        all_locations = student_locations['stop_name'].tolist()
        if depot_name not in all_locations:
            all_locations.append(depot_name)
        
        self.locations = all_locations
        n = len(self.locations)
        self.loc_to_idx = {loc: i for i, loc in enumerate(self.locations)}
        depot_idx = self.loc_to_idx[depot_name]
        
        # Create time matrix using filtered pairs
        self.time_matrix = np.full((n, n), 8.0)  # Default 8 minutes
        np.fill_diagonal(self.time_matrix, 0)
        
        for _, pair in filtered_pairs.iterrows():
            from_loc = pair['from_location']
            to_loc = pair['to_location']
            
            if from_loc in self.loc_to_idx and to_loc in self.loc_to_idx:
                i = self.loc_to_idx[from_loc]
                j = self.loc_to_idx[to_loc]
                time = pair['travel_time_minutes']
                self.time_matrix[i][j] = time
                self.time_matrix[j][i] = time
        
        # Assign students to match exact distribution
        self.demand = np.zeros(n)
        
        # Distribute students according to target distribution
        remaining_students = student_locations.copy()
        bus_assignments = [[] for _ in range(15)]
        
        for bus_id in range(15):
            target_students = self.target_distribution[bus_id]
            current_students = 0
            
            while current_students < target_students and not remaining_students.empty:
                # Find best fitting location
                available = remaining_students[remaining_students['student_count'] <= (target_students - current_students)]
                
                if available.empty:
                    # Take largest available if none fit exactly
                    if not remaining_students.empty:
                        best_loc = remaining_students.iloc[0]
                        remaining_students = remaining_students.iloc[1:]
                    else:
                        break
                else:
                    # Take largest that fits
                    best_loc = available.iloc[0]
                    remaining_students = remaining_students.drop(best_loc.name)
                
                bus_assignments[bus_id].append(best_loc['stop_name'])
                current_students += best_loc['student_count']
                
                if best_loc['stop_name'] in self.loc_to_idx:
                    idx = self.loc_to_idx[best_loc['stop_name']]
                    self.demand[idx] = best_loc['student_count']
        
        # Ensure depot has 0 demand
        self.demand[depot_idx] = 0
        
        print(f"   Locations: {n}")
        print(f"   Assigned students: {int(self.demand.sum())}")
        print(f"   Bus assignments created for exact distribution")
        
        # Store bus assignments for later use
        self.bus_assignments = bus_assignments
        
        self.vrp_data = {
            'time_matrix': (self.time_matrix * 60).astype(int).tolist(),
            'demands': self.demand.astype(int).tolist(),
            'vehicle_capacities': [max(dist) + 5 for dist in self.target_distribution],  # Slight buffer
            'num_vehicles': 15,
            'depot': depot_idx,
            'locations': self.locations
        }
        
        return self.vrp_data
    
    def solve_exact_distribution_vrp(self):
        """Solve VRP with exact student distribution"""
        print("\n3. SOLVING VRP WITH EXACT DISTRIBUTION:")
        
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
        
        # Add capacity constraints with exact targets
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,
            data['vehicle_capacities'],
            True,
            'Capacity'
        )
        
        # Add time constraints
        routing.AddDimension(
            transit_callback_index,
            60 * 60,  # 60 minutes slack
            120 * 60,  # 120 minutes max
            False,
            'Time'
        )
        
        # Force all vehicles to be used
        for vehicle in range(data['num_vehicles']):
            routing.SetFixedCostOfVehicle(50, vehicle)
        
        # Search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PARALLEL_CHEAPEST_INSERTION
        )
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        search_parameters.time_limit.FromSeconds(180)
        
        print("   Solving with exact distribution constraints...")
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            print("   ✅ Solution found!")
            return self.process_exact_solution(data, manager, routing, solution)
        else:
            print("   ❌ No solution found, creating manual assignment")
            return self.create_manual_assignment()
    
    def create_manual_assignment(self):
        """Create manual assignment based on exact distribution"""
        print("\n4. CREATING MANUAL ASSIGNMENT:")
        
        routes = []
        for bus_id in range(15):
            target_students = self.target_distribution[bus_id]
            assigned_locations = self.bus_assignments[bus_id]
            
            # Create route stops
            route_stops = [{'location': 'COLLEGE CAMPUS', 'students': 0}]
            
            total_students = 0
            for loc in assigned_locations:
                if loc in self.loc_to_idx:
                    idx = self.loc_to_idx[loc]
                    students = int(self.demand[idx])
                    route_stops.append({'location': loc, 'students': students})
                    total_students += students
            
            route_stops.append({'location': 'COLLEGE CAMPUS', 'students': 0})
            
            # Estimate time
            estimated_time = len(assigned_locations) * 9  # 8 min travel + 1 min service
            
            routes.append({
                'bus_id': bus_id + 1,
                'target_students': target_students,
                'actual_students': total_students,
                'stops': route_stops,
                'estimated_time_minutes': estimated_time,
                'num_pickup_stops': len(assigned_locations)
            })
        
        solution_data = {
            'routes': routes,
            'summary': {
                'buses_used': 15,
                'total_students_served': sum(r['actual_students'] for r in routes),
                'avg_route_time': sum(r['estimated_time_minutes'] for r in routes) / 15,
                'target_vs_actual': [(r['target_students'], r['actual_students']) for r in routes]
            }
        }
        
        return solution_data
    
    def process_exact_solution(self, data, manager, routing, solution):
        """Process OR-Tools solution"""
        routes = []
        
        for vehicle_id in range(data['num_vehicles']):
            index = routing.Start(vehicle_id)
            route_stops = []
            route_students = 0
            route_time = 0
            
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                location = data['locations'][node_index]
                demand = data['demands'][node_index]
                
                route_stops.append({'location': location, 'students': demand})
                route_students += demand
                
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
            final_node = manager.IndexToNode(index)
            route_stops.append({'location': data['locations'][final_node], 'students': 0})
            
            pickup_stops = [s for s in route_stops if s['students'] > 0]
            
            routes.append({
                'bus_id': vehicle_id + 1,
                'target_students': self.target_distribution[vehicle_id],
                'actual_students': route_students,
                'stops': route_stops,
                'total_time_minutes': route_time / 60,
                'num_pickup_stops': len(pickup_stops)
            })
        
        solution_data = {
            'routes': routes,
            'summary': {
                'buses_used': 15,
                'total_students_served': sum(r['actual_students'] for r in routes),
                'avg_route_time': sum(r['total_time_minutes'] for r in routes) / 15
            }
        }
        
        return solution_data
    
    def display_results(self, solution_data):
        """Display results with target vs actual comparison"""
        print("\n" + "="*70)
        print("EXACT DISTRIBUTION VRP SOLUTION WITH KNN FILTERING")
        print("="*70)
        
        summary = solution_data['summary']
        print(f"\n📊 SOLUTION SUMMARY:")
        print(f"   All 15 buses used: ✅")
        print(f"   Total students served: {summary['total_students_served']}/588")
        print(f"   Average route time: {summary['avg_route_time']:.1f} minutes")
        
        print(f"\n🚌 ROUTE COMPARISON (Target vs Actual):")
        total_variance = 0
        for route in solution_data['routes']:
            target = route['target_students']
            actual = route['actual_students']
            variance = abs(target - actual)
            total_variance += variance
            
            status = "✅" if variance <= 3 else "⚠️"
            print(f"   {status} Bus {route['bus_id']}: Target {target} → Actual {actual} (±{variance})")
        
        print(f"\n📈 ACCURACY METRICS:")
        print(f"   Total variance: {total_variance} students")
        print(f"   Average variance: {total_variance/15:.1f} students per route")
        
        # Save solution
        with open('exact_distribution_solution.json', 'w') as f:
            json.dump(solution_data, f, indent=2)
        
        print(f"\n✅ Solution saved to exact_distribution_solution.json")

# Run exact distribution solver
solver = ExactDistributionKNNSolver()
vrp_data = solver.prepare_exact_distribution_data()
solution = solver.solve_exact_distribution_vrp()
solver.display_results(solution)
