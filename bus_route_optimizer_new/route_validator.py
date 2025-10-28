#!/usr/bin/env python3
"""
Route Validation Tool
Compares optimized routes against reference Hyderabad routes
"""

import json
import pandas as pd
from typing import Dict, List, Set
import math

class RouteValidator:
    def __init__(self):
        self.load_reference_data()
        self.load_optimization_results()
    
    def load_reference_data(self):
        """Load reference routes and location coordinates"""
        # Load coordinates
        self.coords_df = pd.read_csv('locations_with_coords.csv')
        self.location_coords = dict(zip(self.coords_df['name'], 
                                      zip(self.coords_df['latitude'], self.coords_df['longitude'])))
        
        # Parse reference routes from route_directions.txt
        self.reference_routes = self.parse_reference_routes()
    
    def parse_reference_routes(self) -> Dict[int, List[str]]:
        """Parse reference routes from route_directions.txt"""
        routes = {}
        current_route = None
        current_stops = []
        
        with open('route_directions.txt', 'r') as f:
            for line in f:
                line = line.strip()
                if line.startswith('route ') and ':' in line:
                    if current_route is not None:
                        routes[current_route] = current_stops
                    current_route = int(line.split()[1])
                    current_stops = []
                elif line and not line.startswith('S.NO') and not line.startswith('1\t'):
                    # Clean stop name
                    stop = line.split('\t')[-1].strip() if '\t' in line else line
                    if stop and stop != 'Time':
                        current_stops.append(stop)
        
        if current_route is not None:
            routes[current_route] = current_stops
        
        return routes
    
    def load_optimization_results(self):
        """Load optimization results"""
        with open('optimization_results.json', 'r') as f:
            self.optimization_data = json.load(f)
    
    def calculate_distance(self, loc1: str, loc2: str) -> float:
        """Calculate distance between two locations"""
        if loc1 not in self.location_coords or loc2 not in self.location_coords:
            return float('inf')
        
        lat1, lon1 = self.location_coords[loc1]
        lat2, lon2 = self.location_coords[loc2]
        
        # Haversine formula
        R = 6371  # Earth's radius in km
        dlat = math.radians(lat2 - lat1)
        dlon = math.radians(lon2 - lon1)
        a = (math.sin(dlat/2)**2 + 
             math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * 
             math.sin(dlon/2)**2)
        return 2 * R * math.asin(math.sqrt(a))
    
    def find_closest_reference_route(self, optimized_route: List[str]) -> tuple:
        """Find the closest reference route to an optimized route"""
        best_match = None
        best_score = 0
        
        for ref_id, ref_stops in self.reference_routes.items():
            # Calculate overlap score
            opt_set = set(optimized_route)
            ref_set = set(ref_stops)
            overlap = len(opt_set.intersection(ref_set))
            score = overlap / max(len(opt_set), len(ref_set))
            
            if score > best_score:
                best_score = score
                best_match = (ref_id, ref_stops)
        
        return best_match, best_score
    
    def validate_geographical_sequence(self, route_stops: List[str]) -> Dict:
        """Check if route follows geographical logic"""
        issues = []
        total_distance = 0
        
        for i in range(len(route_stops) - 1):
            current = route_stops[i]
            next_stop = route_stops[i + 1]
            distance = self.calculate_distance(current, next_stop)
            
            if distance == float('inf'):
                issues.append(f"Missing coordinates: {current} -> {next_stop}")
            elif distance > 50:  # More than 50km between consecutive stops
                issues.append(f"Large jump: {current} -> {next_stop} ({distance:.1f}km)")
            
            total_distance += distance if distance != float('inf') else 0
        
        return {
            'total_distance_km': round(total_distance, 1),
            'geographical_issues': issues,
            'avg_distance_per_hop': round(total_distance / max(1, len(route_stops) - 1), 1)
        }
    
    def generate_validation_report(self):
        """Generate comprehensive validation report"""
        print("🔍 Route Validation Report")
        print("=" * 50)
        
        # Summary
        total_routes = len(self.optimization_data['routes'])
        print(f"📊 Optimized Routes: {total_routes}")
        print(f"📊 Reference Routes: {len(self.reference_routes)}")
        print()
        
        validation_results = []
        
        for route in self.optimization_data['routes']:
            bus_id = route['bus_id']
            stops = [stop['stop'] for stop in route['stops']]
            
            # Find closest reference route
            closest_ref, similarity = self.find_closest_reference_route(stops)
            
            # Validate geographical sequence
            geo_validation = self.validate_geographical_sequence(stops)
            
            result = {
                'bus_id': bus_id,
                'stops': stops,
                'closest_reference': closest_ref,
                'similarity_score': similarity,
                'geographical_validation': geo_validation
            }
            validation_results.append(result)
            
            # Print route analysis
            print(f"🚌 {bus_id}")
            print(f"   Stops: {len(stops)} | Students: {route['students_served']}")
            print(f"   Route: {' → '.join(stops[:3])}...{stops[-1]}")
            
            if closest_ref:
                ref_id, ref_stops = closest_ref
                print(f"   📍 Closest Reference: Route {ref_id} (similarity: {similarity:.1%})")
                print(f"   📏 Total Distance: {geo_validation['total_distance_km']}km")
                
                if geo_validation['geographical_issues']:
                    print(f"   ⚠️  Issues: {len(geo_validation['geographical_issues'])}")
                    for issue in geo_validation['geographical_issues'][:2]:
                        print(f"      • {issue}")
                else:
                    print(f"   ✅ No geographical issues")
            print()
        
        # Overall analysis
        avg_similarity = sum(r['similarity_score'] for r in validation_results) / len(validation_results)
        routes_with_issues = sum(1 for r in validation_results if r['geographical_validation']['geographical_issues'])
        
        print("📈 Overall Analysis")
        print(f"   Average similarity to reference routes: {avg_similarity:.1%}")
        print(f"   Routes with geographical issues: {routes_with_issues}/{total_routes}")
        
        if avg_similarity < 0.3:
            print("   🔴 LOW similarity - routes may not follow real Hyderabad paths")
        elif avg_similarity < 0.6:
            print("   🟡 MEDIUM similarity - some routes deviate from references")
        else:
            print("   🟢 HIGH similarity - routes align well with references")
        
        return validation_results

if __name__ == "__main__":
    validator = RouteValidator()
    results = validator.generate_validation_report()
