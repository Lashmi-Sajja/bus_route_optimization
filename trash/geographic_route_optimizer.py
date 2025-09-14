import json
import pandas as pd
import numpy as np
from math import radians, cos, sin, asin, sqrt

class GeographicRouteOptimizer:
    def __init__(self):
        print("GEOGRAPHIC ROUTE OPTIMIZER USING ACTUAL COORDINATES")
        print("=" * 60)
        
        # Load solution and coordinates
        with open('optimized_final_solution.json', 'r') as f:
            self.solution = json.load(f)
        
        # Load coordinates
        self.coords_df = pd.read_csv('data_foundation/locations_with_coords.csv')
        print(f"Loaded {len(self.coords_df)} locations with coordinates")
        
        # Create coordinate lookup
        self.coord_lookup = {}
        for _, row in self.coords_df.iterrows():
            self.coord_lookup[row['name']] = (row['latitude'], row['longitude'])
        
        print(f"Coordinate lookup created for {len(self.coord_lookup)} locations")
    
    def haversine_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two points using Haversine formula"""
        # Convert to radians
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        
        # Haversine formula
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        
        # Earth radius in kilometers
        r = 6371
        return c * r
    
    def get_location_coordinates(self, location_name):
        """Get coordinates for a location"""
        # Try exact match first
        if location_name in self.coord_lookup:
            return self.coord_lookup[location_name]
        
        # Try partial matches
        for coord_name, coords in self.coord_lookup.items():
            if location_name.upper() in coord_name.upper() or coord_name.upper() in location_name.upper():
                return coords
        
        # Default to college campus if not found
        if 'COLLEGE CAMPUS' in self.coord_lookup:
            return self.coord_lookup['COLLEGE CAMPUS']
        
        # Fallback coordinates (approximate Hyderabad center)
        return (17.3850, 78.4867)
    
    def calculate_distance_matrix(self, locations):
        """Calculate distance matrix using actual coordinates"""
        n = len(locations)
        distance_matrix = np.zeros((n, n))
        
        coords = []
        for location in locations:
            coords.append(self.get_location_coordinates(location))
        
        for i in range(n):
            for j in range(n):
                if i != j:
                    lat1, lon1 = coords[i]
                    lat2, lon2 = coords[j]
                    distance = self.haversine_distance(lat1, lon1, lat2, lon2)
                    distance_matrix[i][j] = distance
        
        return distance_matrix, coords
    
    def nearest_neighbor_tsp_geographic(self, locations, depot_name="COLLEGE CAMPUS"):
        """Solve TSP using geographic distances"""
        if depot_name not in locations:
            locations = [depot_name] + locations
        
        n = len(locations)
        distance_matrix, coords = self.calculate_distance_matrix(locations)
        
        # Find depot index
        depot_idx = locations.index(depot_name)
        
        # Nearest neighbor starting from depot
        current = depot_idx
        unvisited = set(range(n)) - {depot_idx}
        route = [current]
        total_distance = 0
        
        while unvisited:
            nearest = min(unvisited, key=lambda x: distance_matrix[current][x])
            total_distance += distance_matrix[current][nearest]
            route.append(nearest)
            current = nearest
            unvisited.remove(nearest)
        
        # Return to depot
        total_distance += distance_matrix[current][depot_idx]
        route.append(depot_idx)
        
        # Convert to location names
        route_locations = [locations[i] for i in route]
        
        # Estimate time (distance * 2 + service time)
        total_time = total_distance * 2  # Assume 2 min per km
        total_time += (len(locations) - 1) * 1  # 1 min service per stop
        
        return route_locations, total_distance, total_time
    
    def optimize_route_geographically(self, route_data):
        """Optimize a single route using geographic coordinates"""
        bus_id = route_data['bus_id']
        
        # Get pickup locations and student counts
        pickup_locations = []
        student_counts = {}
        
        if 'stops' in route_data:
            for stop in route_data['stops']:
                if stop['students'] > 0:
                    pickup_locations.append(stop['name'])
                    student_counts[stop['name']] = stop['students']
        
        if not pickup_locations:
            return route_data
        
        # Optimize using geographic TSP
        optimized_sequence, total_distance, total_time = self.nearest_neighbor_tsp_geographic(
            pickup_locations, "COLLEGE CAMPUS"
        )
        
        # Create optimized stops
        optimized_stops = []
        for location in optimized_sequence:
            students = student_counts.get(location, 0)
            optimized_stops.append({
                'name': location,
                'students': students
            })
        
        # Update route data
        optimized_route = route_data.copy()
        optimized_route['stops'] = optimized_stops
        optimized_route['total_distance_km'] = total_distance
        optimized_route['total_time_minutes'] = total_time
        optimized_route['geographic_optimization'] = True
        
        return optimized_route
    
    def optimize_all_routes_geographically(self):
        """Optimize all routes using geographic coordinates"""
        print("\n1. OPTIMIZING ROUTES USING GEOGRAPHIC COORDINATES:")
        
        optimized_routes = []
        
        for route in self.solution['routes']:
            bus_id = route['bus_id']
            original_time = route.get('total_time_minutes', 0)
            
            print(f"   Optimizing Bus {bus_id}: {original_time:.1f}min → ", end="")
            
            optimized_route = self.optimize_route_geographically(route)
            new_time = optimized_route.get('total_time_minutes', original_time)
            new_distance = optimized_route.get('total_distance_km', 0)
            
            print(f"{new_time:.1f}min, {new_distance:.1f}km")
            
            optimized_routes.append(optimized_route)
        
        return optimized_routes
    
    def display_geographic_routes(self, optimized_routes):
        """Display geographically optimized routes"""
        print("\n2. GEOGRAPHICALLY OPTIMIZED ROUTE FLOWS:")
        print("=" * 80)
        
        for route in optimized_routes:
            bus_id = route['bus_id']
            students = route['actual_students']
            time_min = route.get('total_time_minutes', 0)
            distance_km = route.get('total_distance_km', 0)
            
            # Status indicator
            if time_min <= 90:
                status = "🟢"
            elif time_min <= 120:
                status = "🟡"
            else:
                status = "🔴"
            
            print(f"\n{status} BUS {bus_id} - {students} students, {time_min:.1f}min, {distance_km:.1f}km")
            print("-" * 70)
            
            if 'stops' in route and route['stops']:
                stops = route['stops']
                
                print("GEOGRAPHIC ROUTE FLOW:")
                
                for i, stop in enumerate(stops):
                    location = stop['name']
                    student_count = stop['students']
                    
                    # Get coordinates for display
                    coords = self.get_location_coordinates(location)
                    coord_str = f"({coords[0]:.4f}, {coords[1]:.4f})"
                    
                    if i == 0:
                        print(f"  START: {location} {coord_str}")
                    elif i == len(stops) - 1:
                        print(f"    ↓")
                        print(f"  END:   {location} {coord_str}")
                    else:
                        if student_count > 0:
                            print(f"    ↓")
                            print(f"  STOP {i}: {location} ({student_count} students) {coord_str}")
        
        # Summary
        total_time = sum(r.get('total_time_minutes', 0) for r in optimized_routes)
        total_distance = sum(r.get('total_distance_km', 0) for r in optimized_routes)
        avg_time = total_time / len(optimized_routes)
        under_90 = sum(1 for r in optimized_routes if r.get('total_time_minutes', 0) <= 90)
        
        print("\n" + "=" * 80)
        print("GEOGRAPHIC OPTIMIZATION SUMMARY")
        print(f"Total routes: {len(optimized_routes)}")
        print(f"Total distance: {total_distance:.1f} km")
        print(f"Average time: {avg_time:.1f} minutes")
        print(f"Routes ≤ 90min: {under_90}/{len(optimized_routes)} ({under_90/len(optimized_routes)*100:.1f}%)")
    
    def save_geographic_solution(self, optimized_routes):
        """Save geographically optimized solution"""
        
        geographic_solution = {
            'routes': optimized_routes,
            'summary': {
                'total_routes': len(optimized_routes),
                'total_students_served': sum(r['actual_students'] for r in optimized_routes),
                'total_distance_km': sum(r.get('total_distance_km', 0) for r in optimized_routes),
                'avg_route_time': sum(r.get('total_time_minutes', 0) for r in optimized_routes) / len(optimized_routes),
                'routes_under_90min': sum(1 for r in optimized_routes if r.get('total_time_minutes', 0) <= 90),
                'optimization_method': 'Geographic Nearest Neighbor with Haversine Distance'
            }
        }
        
        # Save solution
        with open('geographic_optimized_solution.json', 'w') as f:
            json.dump(geographic_solution, f, indent=2)
        
        # Create detailed CSV
        route_data = []
        for route in optimized_routes:
            if 'stops' in route:
                flow_with_coords = []
                for stop in route['stops']:
                    coords = self.get_location_coordinates(stop['name'])
                    if stop['students'] > 0:
                        flow_with_coords.append(f"{stop['name']} ({stop['students']}) [{coords[0]:.4f},{coords[1]:.4f}]")
                    else:
                        flow_with_coords.append(f"{stop['name']} [{coords[0]:.4f},{coords[1]:.4f}]")
                
                route_data.append({
                    'Bus_ID': route['bus_id'],
                    'Students': route['actual_students'],
                    'Distance_KM': round(route.get('total_distance_km', 0), 2),
                    'Time_Minutes': round(route.get('total_time_minutes', 0), 1),
                    'Geographic_Route_Flow': " → ".join(flow_with_coords)
                })
        
        route_df = pd.DataFrame(route_data)
        route_df.to_csv('geographic_route_flows.csv', index=False)
        
        print(f"\n✅ Geographic solution saved:")
        print(f"   📄 geographic_optimized_solution.json")
        print(f"   📊 geographic_route_flows.csv (with coordinates)")

# Run geographic optimization
optimizer = GeographicRouteOptimizer()
optimized_routes = optimizer.optimize_all_routes_geographically()
optimizer.display_geographic_routes(optimized_routes)
optimizer.save_geographic_solution(optimized_routes)
