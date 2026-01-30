import pandas as pd
import numpy as np
from typing import List, Dict, Tuple, Set
from pathlib import Path
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'happy_ride', 'src'))
from data_processor import DataProcessor

class SmartRouteOptimizer:
    def __init__(self, data_processor: DataProcessor, min_students_per_stop: int = 2):
        self.data_processor = data_processor
        self.min_students_per_stop = min_students_per_stop
        
        self.existing_routes = data_processor.load_existing_routes()
        self.students_df = data_processor.load_student_data()
        self.fleet_config = data_processor.load_fleet_config()
        
        # Get bus capacities
        self.bus_capacities = {bus['route']: bus['seat_capacity'] for bus in self.fleet_config['buses']}
        
        # Count students per stop
        self.stop_students = self.students_df['pickup_location'].value_counts().to_dict()
        
        # Create stop-to-route mapping
        self.stop_to_routes = self._create_stop_route_mapping()
    
    def _create_stop_route_mapping(self) -> Dict[str, List[int]]:
        """Map each stop to routes that serve it"""
        mapping = {}
        for route_id, stops in self.existing_routes.items():
            for stop in stops:
                if stop not in mapping:
                    mapping[stop] = []
                mapping[stop].append(route_id)
        return mapping
    
    def _find_nearby_routes(self, stop: str, exclude_route: int) -> List[int]:
        """Find alternative routes for a stop"""
        if stop in self.stop_to_routes:
            return [r for r in self.stop_to_routes[stop] if r != exclude_route]
        return []
    
    def _can_accommodate_students(self, route_id: int, additional_students: int, optimized_routes: Dict) -> bool:
        """Check if route can accommodate additional students"""
        if route_id not in optimized_routes:
            return False
        
        current_students = sum(self.stop_students.get(stop, 0) for stop in optimized_routes[route_id]['stops'])
        capacity = self.bus_capacities.get(route_id, 50)
        
        return current_students + additional_students <= capacity
    
    def _calculate_route_efficiency(self, stops: List[str]) -> float:
        """Calculate route efficiency (students per stop)"""
        if not stops:
            return 0
        total_students = sum(self.stop_students.get(stop, 0) for stop in stops)
        return total_students / len(stops)
    
    def optimize_routes(self) -> Dict:
        """Optimize routes by removing low-efficiency stops and reassigning students"""
        optimized_routes = {}
        removed_stops = {}
        reassigned_students = {}
        
        # Phase 1: Identify stops to remove (maintain original order)
        for route_id, original_stops in self.existing_routes.items():
            kept_stops = []
            route_removed_stops = []
            
            # Process stops in original order - only remove stops with < min_students
            for stop in original_stops:
                student_count = self.stop_students.get(stop, 0)
                
                # Keep stop if it has enough students
                if student_count >= self.min_students_per_stop:
                    kept_stops.append(stop)
                else:
                    route_removed_stops.append(stop)
            
            # Ensure we keep at least 80% of original stops
            min_stops_to_keep = max(int(len(original_stops) * 0.8), len(kept_stops))
            
            if len(kept_stops) < min_stops_to_keep:
                # Add back removed stops in original order (not by student count)
                stops_to_add_back = min_stops_to_keep - len(kept_stops)
                for stop in original_stops:
                    if stop in route_removed_stops and stops_to_add_back > 0:
                        kept_stops.append(stop)
                        route_removed_stops.remove(stop)
                        stops_to_add_back -= 1
                
                # Re-sort kept_stops to maintain original order
                kept_stops = [stop for stop in original_stops if stop in kept_stops]
            
            optimized_routes[route_id] = {
                'stops': kept_stops,
                'original_stops': original_stops,
                'efficiency': self._calculate_route_efficiency(kept_stops)
            }
            removed_stops[route_id] = route_removed_stops
        
        # Phase 2: Reassign students from removed stops
        total_reassigned = 0
        for route_id, removed_stop_list in removed_stops.items():
            route_reassignments = []
            
            for removed_stop in removed_stop_list:
                students_to_reassign = self.stop_students.get(removed_stop, 0)
                if students_to_reassign == 0:
                    continue
                
                # Find best alternative route
                nearby_routes = self._find_nearby_routes(removed_stop, route_id)
                best_route = None
                
                for alt_route in nearby_routes:
                    if self._can_accommodate_students(alt_route, students_to_reassign, optimized_routes):
                        best_route = alt_route
                        break
                
                if best_route:
                    # Add stop to alternative route if not already there (maintain order)
                    if removed_stop not in optimized_routes[best_route]['stops']:
                        # Find best position to insert (maintain logical order from original route)
                        original_best_route_stops = self.existing_routes[best_route]
                        if removed_stop in original_best_route_stops:
                            # Insert at original position
                            original_pos = original_best_route_stops.index(removed_stop)
                            insert_pos = 0
                            for i, stop in enumerate(optimized_routes[best_route]['stops']):
                                if stop in original_best_route_stops:
                                    if original_best_route_stops.index(stop) < original_pos:
                                        insert_pos = i + 1
                            optimized_routes[best_route]['stops'].insert(insert_pos, removed_stop)
                        else:
                            # Append at end if not in original route
                            optimized_routes[best_route]['stops'].append(removed_stop)
                    
                    route_reassignments.append({
                        'stop': removed_stop,
                        'students': students_to_reassign,
                        'new_route': best_route
                    })
                    total_reassigned += students_to_reassign
            
            reassigned_students[route_id] = route_reassignments
        
        # Calculate results with proper student count updates
        results = {}
        for route_id in self.existing_routes.keys():
            original_stops = self.existing_routes[route_id]
            optimized_stops = optimized_routes[route_id]['stops']
            
            original_student_count = sum(self.stop_students.get(stop, 0) for stop in original_stops)
            
            # Calculate optimized student count including reassigned stops
            optimized_student_count = 0
            for stop in optimized_stops:
                optimized_student_count += self.stop_students.get(stop, 0)
            
            # Add students from stops reassigned TO this route
            for other_route_id, reassignments in reassigned_students.items():
                for reassignment in reassignments:
                    if reassignment['new_route'] == route_id:
                        # Only add if the stop is actually in the optimized route
                        if reassignment['stop'] in optimized_stops:
                            optimized_student_count += reassignment['students']
            
            stops_removed = len(original_stops) - len(optimized_stops)
            efficiency_improvement = optimized_routes[route_id]['efficiency'] - self._calculate_route_efficiency(original_stops)
            
            results[route_id] = {
                'original_stops': original_stops,
                'optimized_stops': optimized_stops,
                'removed_stops': removed_stops.get(route_id, []),
                'reassignments': reassigned_students.get(route_id, []),
                'original_student_count': original_student_count,
                'optimized_student_count': optimized_student_count,
                'stops_removed': stops_removed,
                'efficiency_improvement': efficiency_improvement,
                'route_preserved': len(optimized_stops) / len(original_stops)
            }
        
        return results, reassigned_students

if __name__ == "__main__":
    data_processor = DataProcessor(os.path.join(os.path.dirname(__file__), "..", "happy_ride", "data"))
    optimizer = SmartRouteOptimizer(data_processor, min_students_per_stop=3)
    
    print("Optimizing routes by removing inefficient stops and reassigning students...")
    results, reassigned_students = optimizer.optimize_routes()
    
    print(f"\n=== SMART ROUTE OPTIMIZATION RESULTS ===")
    total_stops_removed = 0
    total_students_affected = 0
    routes_improved = 0
    
    for route_id, result in results.items():
        stops_removed = result['stops_removed']
        efficiency_improvement = result['efficiency_improvement']
        route_preserved = result['route_preserved'] * 100
        
        if stops_removed > 0:
            routes_improved += 1
        
        total_stops_removed += stops_removed
        
        print(f"\nRoute {route_id}:")
        print(f"  Students: {result['original_student_count']} → {result['optimized_student_count']}")
        print(f"  Stops: {len(result['original_stops'])} → {len(result['optimized_stops'])} (-{stops_removed})")
        print(f"  Route preserved: {route_preserved:.1f}%")
        print(f"  Efficiency improvement: {efficiency_improvement:.2f}")
        
        if result['removed_stops']:
            print(f"  Removed stops: {', '.join(result['removed_stops'][:3])}{'...' if len(result['removed_stops']) > 3 else ''}")
        
        if result['reassignments']:
            print(f"  Reassignments: {len(result['reassignments'])} stops moved to other routes")
    
    print(f"\n=== SUMMARY ===")
    print(f"Routes optimized: {routes_improved}/{len(results)}")
    print(f"Total stops removed: {total_stops_removed}")
    print(f"Average route preservation: {sum(r['route_preserved'] for r in results.values()) / len(results) * 100:.1f}%")
    
    # Save detailed results
    output_dir = Path("smart_optimized_routes")
    output_dir.mkdir(exist_ok=True)
    
    for route_id, result in results.items():
        route_file = output_dir / f"Smart_Route_{route_id}.txt"
        with open(route_file, 'w') as f:
            f.write(f"ROUTE {route_id} - SMART OPTIMIZATION\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Students: {result['original_student_count']} → {result['optimized_student_count']}\n")
            f.write(f"Stops removed: {result['stops_removed']}\n")
            f.write(f"Route preserved: {result['route_preserved']*100:.1f}%\n\n")
            
            f.write("ORIGINAL ROUTE:\n")
            for i, stop in enumerate(result['original_stops'], 1):
                students = optimizer.stop_students.get(stop, 0)
                f.write(f"{i:2d}. {stop} ({students} students)\n")
            
            f.write(f"\nOPTIMIZED ROUTE:\n")
            for i, stop in enumerate(result['optimized_stops'], 1):
                students = optimizer.stop_students.get(stop, 0)
                # Add reassigned students if this stop received them
                for other_route_id, reassignments in reassigned_students.items():
                    for reassignment in reassignments:
                        if reassignment['new_route'] == route_id and reassignment['stop'] == stop:
                            students += reassignment['students']
                f.write(f"{i:2d}. {stop} ({students} students)\n")
            
            if result['removed_stops']:
                f.write(f"\nREMOVED STOPS:\n")
                for stop in result['removed_stops']:
                    students = optimizer.stop_students.get(stop, 0)
                    f.write(f"- {stop} ({students} students)\n")
            
            if result['reassignments']:
                f.write(f"\nREASSIGNMENTS:\n")
                for reassignment in result['reassignments']:
                    f.write(f"- {reassignment['stop']} ({reassignment['students']} students) → Route {reassignment['new_route']}\n")
    
    print(f"\n📁 Detailed results saved to 'smart_optimized_routes/' directory")
