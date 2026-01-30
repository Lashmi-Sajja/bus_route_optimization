import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
from pathlib import Path
import sys
sys.path.append('happy_ride/src')
from data_processor import DataProcessor

class GeographicalRouteOptimizer:
    def __init__(self, data_processor: DataProcessor):
        self.data_processor = data_processor
        self.existing_routes = data_processor.load_existing_routes()
        self.students_df = data_processor.load_student_data()
        
        # Create geographical coordinates for stops
        self.stop_coordinates = self._assign_coordinates()
    
    def _assign_coordinates(self) -> Dict[str, Tuple[float, float]]:
        """Assign realistic coordinates based on area names"""
        coordinates = {}
        
        # Define area clusters with approximate coordinates (lat, lon)
        area_coords = {
            # West Hyderabad
            'MIYAPUR': (17.4970, 78.3570),
            'KONDAPUR': (17.4640, 78.3680),
            'HAFEEZPET': (17.4850, 78.3750),
            'GACHIBOWLI': (17.4400, 78.3480),
            'MADINAGUDA': (17.4980, 78.3420),
            'LINGAMPALLY': (17.4950, 78.3250),
            
            # North Hyderabad  
            'KOMPALLY': (17.5450, 78.4890),
            'BOLLARAM': (17.5550, 78.4420),
            'JEEDIMETLA': (17.5050, 78.4150),
            'CHINTAL': (17.5150, 78.4050),
            'SURARAM': (17.5250, 78.4250),
            
            # Central Hyderabad
            'SECUNDERABAD': (17.4400, 78.4980),
            'AMEERPET': (17.4370, 78.4480),
            'ERRAGADDA': (17.4650, 78.4420),
            'PUNJAGUTTA': (17.4220, 78.4520),
            
            # South Hyderabad
            'L.B.NAGAR': (17.3520, 78.5520),
            'DILSUKHNAGAR': (17.3680, 78.5240),
            'TOLICHOWKI': (17.4020, 78.4120),
            'JUBLI HILLS': (17.4320, 78.4080),
        }
        
        # Assign coordinates to all stops
        for route_id, stops in self.existing_routes.items():
            for stop in stops:
                if stop not in coordinates:
                    # Find best matching area
                    best_match = None
                    for area, coord in area_coords.items():
                        if area.upper() in stop.upper():
                            best_match = coord
                            break
                    
                    if best_match:
                        # Add small random offset
                        lat, lon = best_match
                        coordinates[stop] = (
                            lat + np.random.uniform(-0.01, 0.01),
                            lon + np.random.uniform(-0.01, 0.01)
                        )
                    else:
                        # Default random location in Hyderabad
                        coordinates[stop] = (
                            17.4 + np.random.uniform(-0.1, 0.1),
                            78.4 + np.random.uniform(-0.1, 0.1)
                        )
        
        return coordinates
    
    def _calculate_distance(self, stop1: str, stop2: str) -> float:
        """Calculate distance between two stops"""
        if stop1 not in self.stop_coordinates or stop2 not in self.stop_coordinates:
            return 10.0  # Default distance
        
        lat1, lon1 = self.stop_coordinates[stop1]
        lat2, lon2 = self.stop_coordinates[stop2]
        
        # Simple Euclidean distance (scaled for km)
        return np.sqrt((lat2-lat1)**2 + (lon2-lon1)**2) * 111  # ~111 km per degree
    
    def _optimize_route_order(self, stops: List[str]) -> List[str]:
        """Optimize stop order using nearest neighbor heuristic"""
        if len(stops) <= 2:
            return stops
        
        # Start from first stop (depot/starting point)
        optimized = [stops[0]]
        remaining = stops[1:]
        
        current_stop = stops[0]
        
        while remaining:
            # Find nearest unvisited stop
            distances = [self._calculate_distance(current_stop, stop) for stop in remaining]
            nearest_idx = np.argmin(distances)
            nearest_stop = remaining[nearest_idx]
            
            optimized.append(nearest_stop)
            remaining.remove(nearest_stop)
            current_stop = nearest_stop
        
        return optimized
    
    def _calculate_route_distance(self, stops: List[str]) -> float:
        """Calculate total route distance"""
        if len(stops) <= 1:
            return 0
        
        total_distance = 0
        for i in range(len(stops) - 1):
            total_distance += self._calculate_distance(stops[i], stops[i+1])
        
        return total_distance
    
    def optimize_all_routes(self) -> Dict:
        """Optimize all routes using geographical logic"""
        results = {}
        
        # Count students per stop
        stop_students = self.students_df['pickup_location'].value_counts().to_dict()
        
        for route_id, original_stops in self.existing_routes.items():
            print(f"Optimizing Route {route_id}...")
            
            # Calculate students on this route
            route_students = sum(stop_students.get(stop, 0) for stop in original_stops)
            
            # Calculate original distance
            original_distance = self._calculate_route_distance(original_stops)
            
            # Optimize route order
            optimized_stops = self._optimize_route_order(original_stops)
            optimized_distance = self._calculate_route_distance(optimized_stops)
            
            # Calculate improvement
            if original_distance > 0:
                improvement = ((original_distance - optimized_distance) / original_distance) * 100
            else:
                improvement = 0
            
            results[route_id] = {
                'original_stops': original_stops,
                'optimized_stops': optimized_stops,
                'original_distance': original_distance,
                'optimized_distance': optimized_distance,
                'improvement_percent': improvement,
                'distance_saved': original_distance - optimized_distance,
                'student_count': route_students,
                'stop_student_details': {stop: stop_students.get(stop, 0) for stop in original_stops}
            }
        
        return results

if __name__ == "__main__":
    data_processor = DataProcessor("happy_ride/data")
    optimizer = GeographicalRouteOptimizer(data_processor)
    
    print("Optimizing routes using geographical logic...")
    results = optimizer.optimize_all_routes()
    
    print(f"\n=== GEOGRAPHICAL ROUTE OPTIMIZATION RESULTS ===")
    total_improvement = 0
    total_distance_saved = 0
    total_students = 0
    improved_routes = 0
    
    for route_id, result in results.items():
        improvement = result['improvement_percent']
        distance_saved = result['distance_saved']
        student_count = result['student_count']
        
        if improvement > 0:
            improved_routes += 1
        
        total_improvement += improvement
        total_distance_saved += distance_saved
        total_students += student_count
        
        print(f"\nRoute {route_id}:")
        print(f"  Students: {student_count}")
        print(f"  Distance saved: {distance_saved:.1f} km ({improvement:.1f}%)")
        print(f"  Original: {result['original_distance']:.1f} km")
        print(f"  Optimized: {result['optimized_distance']:.1f} km")
    
    avg_improvement = total_improvement / len(results)
    print(f"\n=== SUMMARY ===")
    print(f"Total students: {total_students}")
    print(f"Routes improved: {improved_routes}/{len(results)}")
    print(f"Average improvement: {avg_improvement:.1f}%")
    print(f"Total distance saved: {total_distance_saved:.1f} km")
    
    # Save results
    output_dir = Path("geographical_optimized_routes")
    output_dir.mkdir(exist_ok=True)
    
    for route_id, result in results.items():
        route_file = output_dir / f"Geographical_Route_{route_id}.txt"
        with open(route_file, 'w') as f:
            f.write(f"ROUTE {route_id} - GEOGRAPHICAL OPTIMIZATION\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Students: {result['student_count']}\n")
            f.write(f"Distance saved: {result['distance_saved']:.1f} km ({result['improvement_percent']:.1f}%)\n\n")
            
            f.write("ORIGINAL ROUTE:\n")
            for i, stop in enumerate(result['original_stops'], 1):
                students_at_stop = result['stop_student_details'][stop]
                f.write(f"{i:2d}. {stop} ({students_at_stop} students)\n")
            f.write(f"Total distance: {result['original_distance']:.1f} km\n\n")
            
            f.write("OPTIMIZED ROUTE:\n")
            for i, stop in enumerate(result['optimized_stops'], 1):
                students_at_stop = result['stop_student_details'][stop]
                f.write(f"{i:2d}. {stop} ({students_at_stop} students)\n")
            f.write(f"Total distance: {result['optimized_distance']:.1f} km\n")
    
    print(f"\n📁 Results saved to 'geographical_optimized_routes/' directory")
