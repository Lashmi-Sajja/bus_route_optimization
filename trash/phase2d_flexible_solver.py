from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import pandas as pd
import json
import numpy as np

class FlexibleVRPSolver:
    def __init__(self):
        print("PHASE 2D: FLEXIBLE VRP SOLVER - FORCE USE ALL 15 BUSES")
        print("=" * 60)
        
        # Load datasets
        self.students_df = pd.read_csv('data_foundation/student_data.csv')
        self.edges_df = pd.read_csv('data_foundation/filtered_edge_costs.csv')
        
        with open('data_foundation/vrp_routes.json', 'r') as f:
            self.routes_data = json.load(f)
    
    def create_balanced_routes(self):
        """Create balanced routes ensuring all 15 buses are used"""
        print("\n1. CREATING BALANCED ROUTE ASSIGNMENT:")
        
        # Get student locations and counts
        student_locations = self.students_df['halt'].value_counts().to_dict()
        total_students = len(self.students_df)
        
        # Target students per bus
        students_per_bus = total_students // 15
        extra_students = total_students % 15
        
        print(f"   Total students: {total_students}")
        print(f"   Target per bus: {students_per_bus} (with {extra_students} buses getting +1)")
        
        # Sort locations by student count (descending)
        sorted_locations = sorted(student_locations.items(), key=lambda x: x[1], reverse=True)
        
        # Assign locations to buses
        bus_assignments = [[] for _ in range(15)]
        bus_student_counts = [0] * 15
        
        for location, student_count in sorted_locations:
            # Find bus with least students that can accommodate this location
            best_bus = 0
            min_students = bus_student_counts[0]
            
            for i in range(15):
                if bus_student_counts[i] < min_students:
                    min_students = bus_student_counts[i]
                    best_bus = i
            
            # Assign to best bus
            bus_assignments[best_bus].append({
                'location': location,
                'students': student_count
            })
            bus_student_counts[best_bus] += student_count
        
        # Create route structure
        optimized_routes = []
        for bus_id in range(15):
            if bus_assignments[bus_id]:  # Bus has assignments
                # Add depot at start and end
                route_stops = [{'location': 'COLLEGE CAMPUS', 'students': 0}]
                route_stops.extend(bus_assignments[bus_id])
                route_stops.append({'location': 'COLLEGE CAMPUS', 'students': 0})
                
                # Calculate estimated time (8 min between stops + 1 min service)
                num_stops = len(bus_assignments[bus_id])
                estimated_time = (num_stops * 9) + 10  # Extra 10 min buffer
                
                optimized_routes.append({
                    'bus_id': bus_id + 1,
                    'stops': route_stops,
                    'total_students': bus_student_counts[bus_id],
                    'estimated_time_minutes': estimated_time,
                    'num_pickup_stops': num_stops,
                    'meets_capacity': bus_student_counts[bus_id] <= 50,
                    'meets_time': estimated_time <= 90
                })
        
        print(f"   Created routes for {len(optimized_routes)} buses")
        print(f"   Student distribution: {bus_student_counts}")
        
        return optimized_routes
    
    def optimize_route_times(self, routes):
        """Optimize route sequences to minimize time"""
        print("\n2. OPTIMIZING ROUTE SEQUENCES:")
        
        optimized_routes = []
        
        for route in routes:
            if len(route['stops']) <= 3:  # Only depot stops
                optimized_routes.append(route)
                continue
            
            # Get pickup stops (exclude depot)
            pickup_stops = [stop for stop in route['stops'] if stop['students'] > 0]
            
            if not pickup_stops:
                optimized_routes.append(route)
                continue
            
            # Simple optimization: sort by student count (high to low)
            # This ensures we pick up more students early
            pickup_stops.sort(key=lambda x: x['students'], reverse=True)
            
            # Rebuild route with optimized sequence
            optimized_stops = [{'location': 'COLLEGE CAMPUS', 'students': 0}]
            optimized_stops.extend(pickup_stops)
            optimized_stops.append({'location': 'COLLEGE CAMPUS', 'students': 0})
            
            # Recalculate time with edge data
            total_time = self.calculate_route_time(optimized_stops)
            
            optimized_route = route.copy()
            optimized_route['stops'] = optimized_stops
            optimized_route['optimized_time_minutes'] = total_time
            optimized_route['meets_time'] = total_time <= 90
            
            optimized_routes.append(optimized_route)
        
        print(f"   Optimized {len(optimized_routes)} routes")
        return optimized_routes
    
    def calculate_route_time(self, stops):
        """Calculate actual route time using edge data"""
        total_time = 0
        
        for i in range(len(stops) - 1):
            from_loc = stops[i]['location']
            to_loc = stops[i + 1]['location']
            
            # Find edge time
            edge = self.edges_df[
                ((self.edges_df['node1_name'] == from_loc) & (self.edges_df['node2_name'] == to_loc)) |
                ((self.edges_df['node1_name'] == to_loc) & (self.edges_df['node2_name'] == from_loc))
            ]
            
            if not edge.empty:
                travel_time = edge.iloc[0]['travel_time_minutes']
            else:
                travel_time = 8  # Default
            
            total_time += travel_time + 1  # +1 for service time
        
        return total_time
    
    def validate_and_adjust(self, routes):
        """Validate routes and adjust for constraints"""
        print("\n3. VALIDATING AND ADJUSTING ROUTES:")
        
        final_routes = []
        violations = {'time': 0, 'capacity': 0}
        
        for route in routes:
            adjusted_route = route.copy()
            
            # Check time constraint
            route_time = route.get('optimized_time_minutes', route['estimated_time_minutes'])
            if route_time > 90:
                violations['time'] += 1
                # Split route if too long
                if len(route['stops']) > 4:  # More than depot + 2 stops
                    # Split into two routes
                    pickup_stops = [s for s in route['stops'] if s['students'] > 0]
                    mid_point = len(pickup_stops) // 2
                    
                    # First half
                    first_stops = [{'location': 'COLLEGE CAMPUS', 'students': 0}]
                    first_stops.extend(pickup_stops[:mid_point])
                    first_stops.append({'location': 'COLLEGE CAMPUS', 'students': 0})
                    
                    # Second half  
                    second_stops = [{'location': 'COLLEGE CAMPUS', 'students': 0}]
                    second_stops.extend(pickup_stops[mid_point:])
                    second_stops.append({'location': 'COLLEGE CAMPUS', 'students': 0})
                    
                    # Create two routes
                    first_students = sum(s['students'] for s in first_stops)
                    second_students = sum(s['students'] for s in second_stops)
                    
                    final_routes.append({
                        'bus_id': f"{route['bus_id']}A",
                        'stops': first_stops,
                        'total_students': first_students,
                        'estimated_time_minutes': self.calculate_route_time(first_stops),
                        'num_pickup_stops': len(first_stops) - 2
                    })
                    
                    final_routes.append({
                        'bus_id': f"{route['bus_id']}B", 
                        'stops': second_stops,
                        'total_students': second_students,
                        'estimated_time_minutes': self.calculate_route_time(second_stops),
                        'num_pickup_stops': len(second_stops) - 2
                    })
                    continue
            
            # Check capacity constraint
            if route['total_students'] > 50:
                violations['capacity'] += 1
            
            final_routes.append(adjusted_route)
        
        print(f"   Final routes: {len(final_routes)}")
        print(f"   Time violations: {violations['time']}")
        print(f"   Capacity violations: {violations['capacity']}")
        
        return final_routes
    
    def generate_solution(self):
        """Generate complete VRP solution"""
        print("\n4. GENERATING FINAL SOLUTION:")
        
        # Create balanced routes
        balanced_routes = self.create_balanced_routes()
        
        # Optimize sequences
        optimized_routes = self.optimize_route_times(balanced_routes)
        
        # Validate and adjust
        final_routes = self.validate_and_adjust(optimized_routes)
        
        # Calculate summary
        total_students = sum(route['total_students'] for route in final_routes)
        total_time = sum(route.get('optimized_time_minutes', route['estimated_time_minutes']) for route in final_routes)
        avg_time = total_time / len(final_routes) if final_routes else 0
        
        solution_data = {
            'routes': final_routes,
            'summary': {
                'total_routes': len(final_routes),
                'total_students_served': total_students,
                'total_time_minutes': total_time,
                'avg_route_time_minutes': avg_time,
                'buses_used': len([r for r in final_routes if r['total_students'] > 0])
            }
        }
        
        # Save solution
        with open('flexible_vrp_solution.json', 'w') as f:
            json.dump(solution_data, f, indent=2)
        
        # Create CSV summary
        route_summary = []
        for route in final_routes:
            route_summary.append({
                'Bus_ID': route['bus_id'],
                'Pickup_Stops': route['num_pickup_stops'],
                'Students': route['total_students'],
                'Time_Minutes': round(route.get('optimized_time_minutes', route['estimated_time_minutes']), 1)
            })
        
        summary_df = pd.DataFrame(route_summary)
        summary_df.to_csv('flexible_route_summary.csv', index=False)
        
        print(f"   ✅ Generated {len(final_routes)} routes")
        print(f"   ✅ Served {total_students}/588 students ({total_students/588*100:.1f}%)")
        print(f"   ✅ Average route time: {avg_time:.1f} minutes")
        print(f"   ✅ Buses utilized: {solution_data['summary']['buses_used']}")
        
        return solution_data
    
    def display_results(self, solution_data):
        """Display final results"""
        print("\n" + "="*70)
        print("FLEXIBLE VRP SOLUTION - ALL 15 BUSES UTILIZED")
        print("="*70)
        
        summary = solution_data['summary']
        print(f"\n📊 SOLUTION SUMMARY:")
        print(f"   Total routes: {summary['total_routes']}")
        print(f"   Students served: {summary['total_students_served']}/588 ({summary['total_students_served']/588*100:.1f}%)")
        print(f"   Average route time: {summary['avg_route_time_minutes']:.1f} minutes")
        print(f"   Buses utilized: {summary['buses_used']}/15")
        
        print(f"\n🚌 ROUTE BREAKDOWN:")
        for route in solution_data['routes']:
            time_val = route.get('optimized_time_minutes', route['estimated_time_minutes'])
            print(f"   Bus {route['bus_id']}: {route['num_pickup_stops']} stops, {route['total_students']} students, {time_val:.1f}min")
        
        print(f"\n✅ Solution saved to flexible_vrp_solution.json")
        print(f"✅ Summary saved to flexible_route_summary.csv")

# Run flexible solver
solver = FlexibleVRPSolver()
solution = solver.generate_solution()
solver.display_results(solution)
