import json
import pandas as pd
import numpy as np

class ProperRouteFlowsNN:
    def __init__(self):
        print("PROPER ROUTE FLOWS USING NEAREST NEIGHBOR ALGORITHM")
        print("=" * 60)
        
        # Load optimized solution
        with open('optimized_final_solution.json', 'r') as f:
            self.solution = json.load(f)
        
        # Load travel time data
        self.pairs_df = pd.read_csv('all_route_pairs_complete.csv')
        
        print(f"Loaded {len(self.solution['routes'])} routes")
        print(f"Loaded {len(self.pairs_df)} travel time pairs")
    
    def create_time_matrix(self, locations):
        """Create time matrix for given locations"""
        n = len(locations)
        time_matrix = np.full((n, n), 999.0)  # High default for no connection
        np.fill_diagonal(time_matrix, 0)
        
        # Fill with actual travel times
        for _, pair in self.pairs_df.iterrows():
            from_loc = pair['from_location']
            to_loc = pair['to_location']
            
            if from_loc in locations and to_loc in locations:
                i = locations.index(from_loc)
                j = locations.index(to_loc)
                time = pair['travel_time_minutes']
                
                time_matrix[i][j] = time
                time_matrix[j][i] = time
        
        # Fill missing connections with reasonable estimates
        for i in range(n):
            for j in range(n):
                if time_matrix[i][j] == 999.0 and i != j:
                    time_matrix[i][j] = 15.0  # Default 15 minutes for unknown connections
        
        return time_matrix
    
    def nearest_neighbor_tsp(self, locations, time_matrix, start_depot_idx):
        """Solve TSP using Nearest Neighbor algorithm"""
        n = len(locations)
        
        # Start from depot
        current = start_depot_idx
        unvisited = set(range(n)) - {start_depot_idx}
        route = [current]
        total_time = 0
        
        # Visit all locations using nearest neighbor
        while unvisited:
            nearest = min(unvisited, key=lambda x: time_matrix[current][x])
            total_time += time_matrix[current][nearest]
            
            # Add service time (1 minute) for pickup stops
            if nearest != start_depot_idx:
                total_time += 1
            
            route.append(nearest)
            current = nearest
            unvisited.remove(nearest)
        
        # Return to depot
        total_time += time_matrix[current][start_depot_idx]
        route.append(start_depot_idx)
        
        return route, total_time
    
    def optimize_single_route(self, route_data):
        """Optimize a single route using Nearest Neighbor"""
        bus_id = route_data['bus_id']
        
        # Get all locations for this route
        pickup_locations = []
        student_counts = {}
        
        if 'stops' in route_data:
            for stop in route_data['stops']:
                if stop['students'] > 0:
                    pickup_locations.append(stop['name'])
                    student_counts[stop['name']] = stop['students']
        
        if not pickup_locations:
            return route_data
        
        # Add depot
        depot = "COLLEGE CAMPUS"
        all_locations = [depot] + pickup_locations
        depot_idx = 0
        
        # Create time matrix
        time_matrix = self.create_time_matrix(all_locations)
        
        # Apply Nearest Neighbor TSP
        optimal_route, total_time = self.nearest_neighbor_tsp(all_locations, time_matrix, depot_idx)
        
        # Create optimized route sequence
        optimized_stops = []
        for idx in optimal_route:
            location = all_locations[idx]
            students = student_counts.get(location, 0)
            optimized_stops.append({
                'name': location,
                'students': students
            })
        
        # Update route data
        optimized_route_data = route_data.copy()
        optimized_route_data['stops'] = optimized_stops
        optimized_route_data['total_time_minutes'] = total_time
        optimized_route_data['optimized'] = True
        
        return optimized_route_data
    
    def optimize_all_routes(self):
        """Optimize all routes using Nearest Neighbor"""
        print("\n1. OPTIMIZING ROUTES USING NEAREST NEIGHBOR:")
        
        optimized_routes = []
        
        for route in self.solution['routes']:
            bus_id = route['bus_id']
            original_time = route.get('total_time_minutes', 0)
            
            print(f"   Optimizing Bus {bus_id}: {original_time:.1f}min → ", end="")
            
            optimized_route = self.optimize_single_route(route)
            new_time = optimized_route['total_time_minutes']
            
            improvement = original_time - new_time
            print(f"{new_time:.1f}min (Δ{improvement:+.1f}min)")
            
            optimized_routes.append(optimized_route)
        
        return optimized_routes
    
    def display_proper_route_flows(self, optimized_routes):
        """Display geographically correct route flows"""
        print("\n2. PROPER ROUTE FLOWS (GEOGRAPHICALLY OPTIMIZED):")
        print("=" * 80)
        
        for route in optimized_routes:
            bus_id = route['bus_id']
            students = route['actual_students']
            time_min = route['total_time_minutes']
            
            # Status indicator
            if time_min <= 90:
                status = "🟢"
            elif time_min <= 120:
                status = "🟡"
            else:
                status = "🔴"
            
            print(f"\n{status} BUS {bus_id} - {students} students, {time_min:.1f} minutes")
            print("-" * 60)
            
            if 'stops' in route and route['stops']:
                stops = route['stops']
                
                print("OPTIMIZED ROUTE FLOW (Nearest Neighbor):")
                
                for i, stop in enumerate(stops):
                    location = stop['name']
                    student_count = stop['students']
                    
                    if i == 0:
                        print(f"  START: {location}")
                    elif i == len(stops) - 1:
                        print(f"    ↓")
                        print(f"  END:   {location}")
                    else:
                        if student_count > 0:
                            print(f"    ↓")
                            print(f"  STOP {i}: {location} ({student_count} students)")
                        else:
                            print(f"    ↓")
                            print(f"  PASS:  {location}")
        
        # Summary
        total_time = sum(r['total_time_minutes'] for r in optimized_routes)
        avg_time = total_time / len(optimized_routes)
        under_90 = sum(1 for r in optimized_routes if r['total_time_minutes'] <= 90)
        
        print("\n" + "=" * 80)
        print("NEAREST NEIGHBOR OPTIMIZATION SUMMARY")
        print(f"Total routes: {len(optimized_routes)}")
        print(f"Average time: {avg_time:.1f} minutes")
        print(f"Routes ≤ 90min: {under_90}/{len(optimized_routes)} ({under_90/len(optimized_routes)*100:.1f}%)")
    
    def save_optimized_solution(self, optimized_routes):
        """Save the geographically optimized solution"""
        
        optimized_solution = {
            'routes': optimized_routes,
            'summary': {
                'total_routes': len(optimized_routes),
                'total_students_served': sum(r['actual_students'] for r in optimized_routes),
                'avg_route_time': sum(r['total_time_minutes'] for r in optimized_routes) / len(optimized_routes),
                'routes_under_90min': sum(1 for r in optimized_routes if r['total_time_minutes'] <= 90),
                'optimization_method': 'Nearest Neighbor TSP'
            }
        }
        
        # Save JSON
        with open('geographically_optimized_solution.json', 'w') as f:
            json.dump(optimized_solution, f, indent=2)
        
        # Create flow CSV
        flow_data = []
        for route in optimized_routes:
            if 'stops' in route:
                flow_locations = []
                for stop in route['stops']:
                    if stop['students'] > 0:
                        flow_locations.append(f"{stop['name']} ({stop['students']})")
                    else:
                        flow_locations.append(stop['name'])
                
                flow_string = " → ".join(flow_locations)
                
                flow_data.append({
                    'Bus_ID': route['bus_id'],
                    'Students': route['actual_students'],
                    'Time_Minutes': round(route['total_time_minutes'], 1),
                    'Optimized_Route_Flow': flow_string
                })
        
        flow_df = pd.DataFrame(flow_data)
        flow_df.to_csv('geographically_optimized_flows.csv', index=False)
        
        print(f"\n✅ Geographically optimized solution saved:")
        print(f"   📄 geographically_optimized_solution.json")
        print(f"   📊 geographically_optimized_flows.csv")

# Run proper route optimization
optimizer = ProperRouteFlowsNN()
optimized_routes = optimizer.optimize_all_routes()
optimizer.display_proper_route_flows(optimized_routes)
optimizer.save_optimized_solution(optimized_routes)
