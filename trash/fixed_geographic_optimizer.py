import json
import pandas as pd
import numpy as np
from math import radians, cos, sin, asin, sqrt

class FixedGeographicOptimizer:
    def __init__(self):
        print("FIXED GEOGRAPHIC ROUTE OPTIMIZER")
        print("=" * 40)
        
        # Load solution
        with open('optimized_final_solution.json', 'r') as f:
            self.solution = json.load(f)
        
        # Load and clean coordinates
        self.coords_df = pd.read_csv('data_foundation/locations_with_coords.csv')
        
        # Clean coordinate data
        self.coords_df['latitude'] = pd.to_numeric(self.coords_df['latitude'], errors='coerce')
        self.coords_df['longitude'] = pd.to_numeric(self.coords_df['longitude'], errors='coerce')
        
        # Remove rows with invalid coordinates
        self.coords_df = self.coords_df.dropna(subset=['latitude', 'longitude'])
        
        print(f"Loaded {len(self.coords_df)} valid locations with coordinates")
        
        # Create coordinate lookup
        self.coord_lookup = {}
        for _, row in self.coords_df.iterrows():
            self.coord_lookup[row['name']] = (float(row['latitude']), float(row['longitude']))
    
    def haversine_distance(self, lat1, lon1, lat2, lon2):
        """Calculate distance between two points"""
        try:
            lat1, lon1, lat2, lon2 = map(float, [lat1, lon1, lat2, lon2])
            lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
            
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
            c = 2 * asin(sqrt(a))
            
            return c * 6371  # Earth radius in km
        except:
            return 10.0  # Default distance
    
    def get_coordinates(self, location_name):
        """Get coordinates for a location with fuzzy matching"""
        # Exact match
        if location_name in self.coord_lookup:
            return self.coord_lookup[location_name]
        
        # Fuzzy match
        location_upper = location_name.upper()
        for name, coords in self.coord_lookup.items():
            name_upper = name.upper()
            if location_upper in name_upper or name_upper in location_upper:
                return coords
        
        # Default to Hyderabad center
        return (17.3850, 78.4867)
    
    def optimize_route_geographic(self, route_data):
        """Optimize route using geographic nearest neighbor"""
        bus_id = route_data['bus_id']
        
        # Get pickup locations
        pickup_locations = []
        student_counts = {}
        
        if 'stops' in route_data:
            for stop in route_data['stops']:
                if stop['students'] > 0:
                    pickup_locations.append(stop['name'])
                    student_counts[stop['name']] = stop['students']
        
        if not pickup_locations:
            return route_data
        
        # Get coordinates for all locations
        depot_coords = self.get_coordinates("COLLEGE CAMPUS")
        location_coords = {}
        
        for location in pickup_locations:
            location_coords[location] = self.get_coordinates(location)
        
        # Nearest neighbor TSP starting from depot
        route_sequence = ["COLLEGE CAMPUS"]
        current_coords = depot_coords
        remaining_locations = pickup_locations.copy()
        total_distance = 0
        
        while remaining_locations:
            # Find nearest location
            nearest_location = None
            min_distance = float('inf')
            
            for location in remaining_locations:
                coords = location_coords[location]
                distance = self.haversine_distance(
                    current_coords[0], current_coords[1],
                    coords[0], coords[1]
                )
                
                if distance < min_distance:
                    min_distance = distance
                    nearest_location = location
            
            # Add to route
            route_sequence.append(nearest_location)
            total_distance += min_distance
            current_coords = location_coords[nearest_location]
            remaining_locations.remove(nearest_location)
        
        # Return to depot
        final_distance = self.haversine_distance(
            current_coords[0], current_coords[1],
            depot_coords[0], depot_coords[1]
        )
        total_distance += final_distance
        route_sequence.append("COLLEGE CAMPUS")
        
        # Create optimized stops
        optimized_stops = []
        for location in route_sequence:
            students = student_counts.get(location, 0)
            optimized_stops.append({
                'name': location,
                'students': students
            })
        
        # Estimate time (2 min per km + 1 min service per stop)
        estimated_time = total_distance * 2 + len(pickup_locations) * 1
        
        # Update route
        optimized_route = route_data.copy()
        optimized_route['stops'] = optimized_stops
        optimized_route['total_distance_km'] = total_distance
        optimized_route['total_time_minutes'] = estimated_time
        
        return optimized_route
    
    def optimize_all_routes(self):
        """Optimize all routes geographically"""
        print("\n1. GEOGRAPHIC OPTIMIZATION RESULTS:")
        
        optimized_routes = []
        
        for route in self.solution['routes']:
            bus_id = route['bus_id']
            original_time = route.get('total_time_minutes', 0)
            
            optimized_route = self.optimize_route_geographic(route)
            new_time = optimized_route.get('total_time_minutes', 0)
            new_distance = optimized_route.get('total_distance_km', 0)
            
            print(f"   Bus {bus_id}: {original_time:.1f}min → {new_time:.1f}min, {new_distance:.1f}km")
            
            optimized_routes.append(optimized_route)
        
        return optimized_routes
    
    def display_geographic_flows(self, optimized_routes):
        """Display geographic route flows with coordinates"""
        print("\n2. GEOGRAPHIC ROUTE FLOWS WITH COORDINATES:")
        print("=" * 80)
        
        for route in optimized_routes[:5]:  # Show first 5 routes
            bus_id = route['bus_id']
            students = route['actual_students']
            time_min = route.get('total_time_minutes', 0)
            distance_km = route.get('total_distance_km', 0)
            
            status = "🟢" if time_min <= 90 else "🟡" if time_min <= 120 else "🔴"
            
            print(f"\n{status} BUS {bus_id} - {students} students, {time_min:.1f}min, {distance_km:.1f}km")
            print("-" * 60)
            
            if 'stops' in route:
                for i, stop in enumerate(route['stops']):
                    location = stop['name']
                    students_count = stop['students']
                    coords = self.get_coordinates(location)
                    
                    if i == 0:
                        print(f"  START: {location} ({coords[0]:.4f}, {coords[1]:.4f})")
                    elif i == len(route['stops']) - 1:
                        print(f"    ↓")
                        print(f"  END:   {location} ({coords[0]:.4f}, {coords[1]:.4f})")
                    else:
                        print(f"    ↓")
                        if students_count > 0:
                            print(f"  STOP {i}: {location} ({students_count} students) ({coords[0]:.4f}, {coords[1]:.4f})")
        
        if len(optimized_routes) > 5:
            print(f"\n... and {len(optimized_routes) - 5} more routes")
        
        # Summary
        avg_time = sum(r.get('total_time_minutes', 0) for r in optimized_routes) / len(optimized_routes)
        total_distance = sum(r.get('total_distance_km', 0) for r in optimized_routes)
        under_90 = sum(1 for r in optimized_routes if r.get('total_time_minutes', 0) <= 90)
        
        print(f"\n📊 GEOGRAPHIC OPTIMIZATION SUMMARY:")
        print(f"   Total distance: {total_distance:.1f} km")
        print(f"   Average time: {avg_time:.1f} minutes")
        print(f"   Routes ≤ 90min: {under_90}/{len(optimized_routes)} ({under_90/len(optimized_routes)*100:.1f}%)")
    
    def save_results(self, optimized_routes):
        """Save geographic optimization results"""
        
        # Save JSON
        result = {
            'routes': optimized_routes,
            'summary': {
                'optimization_method': 'Geographic Nearest Neighbor with Haversine Distance',
                'total_routes': len(optimized_routes),
                'total_distance_km': sum(r.get('total_distance_km', 0) for r in optimized_routes),
                'avg_time_minutes': sum(r.get('total_time_minutes', 0) for r in optimized_routes) / len(optimized_routes)
            }
        }
        
        with open('final_geographic_solution.json', 'w') as f:
            json.dump(result, f, indent=2)
        
        # Save CSV with coordinates
        csv_data = []
        for route in optimized_routes:
            if 'stops' in route:
                flow_parts = []
                for stop in route['stops']:
                    coords = self.get_coordinates(stop['name'])
                    if stop['students'] > 0:
                        flow_parts.append(f"{stop['name']}({stop['students']}) [{coords[0]:.4f},{coords[1]:.4f}]")
                    else:
                        flow_parts.append(f"{stop['name']} [{coords[0]:.4f},{coords[1]:.4f}]")
                
                csv_data.append({
                    'Bus_ID': route['bus_id'],
                    'Students': route['actual_students'],
                    'Distance_KM': round(route.get('total_distance_km', 0), 2),
                    'Time_Minutes': round(route.get('total_time_minutes', 0), 1),
                    'Geographic_Flow': " → ".join(flow_parts)
                })
        
        pd.DataFrame(csv_data).to_csv('final_geographic_flows.csv', index=False)
        
        print(f"\n✅ Geographic solution saved:")
        print(f"   📄 final_geographic_solution.json")
        print(f"   📊 final_geographic_flows.csv")

# Run fixed geographic optimization
optimizer = FixedGeographicOptimizer()
optimized_routes = optimizer.optimize_all_routes()
optimizer.display_geographic_flows(optimized_routes)
optimizer.save_results(optimized_routes)
