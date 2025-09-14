from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import pandas as pd
import json
import numpy as np

class FinalExactDistributionSolver:
    def __init__(self):
        print("FINAL EXACT DISTRIBUTION VRP SOLVER")
        print("=" * 50)
        
        # Exact student distribution as provided
        self.target_distribution = [35, 33, 51, 43, 51, 34, 46, 45, 29, 32, 51, 48, 41, 10, 39]
        
        print(f"Target distribution: {self.target_distribution}")
        print(f"Total target students: {sum(self.target_distribution)}")
        
        # Load datasets
        self.students_df = pd.read_csv('data_foundation/student_data.csv')
        self.pairs_df = pd.read_csv('all_route_pairs_complete.csv')
        self.stops_students_df = pd.read_csv('route_stops_with_students.csv')
        
        with open('data_foundation/vrp_routes.json', 'r') as f:
            self.routes_json = json.load(f)
    
    def create_student_assignments(self):
        """Create student assignments matching exact distribution"""
        print("\n1. CREATING STUDENT ASSIGNMENTS FOR EXACT DISTRIBUTION:")
        
        # Get all students and their stops
        student_stops = self.students_df.groupby('halt').size().reset_index(name='student_count')
        student_stops = student_stops.sort_values('student_count', ascending=False)
        
        print(f"   Available stops with students: {len(student_stops)}")
        print(f"   Total students to assign: {len(self.students_df)}")
        
        # Assign students to buses to match target distribution
        bus_assignments = []
        remaining_stops = student_stops.copy()
        
        for bus_id in range(15):
            target = self.target_distribution[bus_id]
            current_assignment = {'bus_id': bus_id + 1, 'target': target, 'stops': [], 'actual': 0}
            
            # Assign stops to reach target
            while current_assignment['actual'] < target and not remaining_stops.empty:
                # Find best fitting stop
                needed = target - current_assignment['actual']
                
                # Try to find exact match first
                exact_match = remaining_stops[remaining_stops['student_count'] == needed]
                if not exact_match.empty:
                    best_stop = exact_match.iloc[0]
                else:
                    # Find largest stop that doesn't exceed target
                    suitable = remaining_stops[remaining_stops['student_count'] <= needed]
                    if not suitable.empty:
                        best_stop = suitable.iloc[0]
                    else:
                        # Take smallest available if nothing fits
                        best_stop = remaining_stops.iloc[-1]
                
                # Assign this stop
                current_assignment['stops'].append({
                    'name': best_stop['halt'],
                    'students': best_stop['student_count']
                })
                current_assignment['actual'] += best_stop['student_count']
                
                # Remove from remaining
                remaining_stops = remaining_stops.drop(best_stop.name)
                
                if remaining_stops.empty:
                    break
            
            bus_assignments.append(current_assignment)
        
        # Handle any remaining students
        if not remaining_stops.empty:
            print(f"   ⚠️  {len(remaining_stops)} stops with {remaining_stops['student_count'].sum()} students unassigned")
            # Distribute to buses with lowest actual counts
            for _, stop in remaining_stops.iterrows():
                # Find bus with most room
                bus_with_room = min(bus_assignments, key=lambda x: x['actual'])
                bus_with_room['stops'].append({
                    'name': stop['halt'],
                    'students': stop['student_count']
                })
                bus_with_room['actual'] += stop['student_count']
        
        self.bus_assignments = bus_assignments
        
        # Print assignment summary
        print(f"\n   ASSIGNMENT SUMMARY:")
        total_assigned = 0
        for assignment in bus_assignments:
            variance = abs(assignment['target'] - assignment['actual'])
            total_assigned += assignment['actual']
            print(f"   Bus {assignment['bus_id']}: Target {assignment['target']} → Actual {assignment['actual']} (±{variance})")
        
        print(f"   Total assigned: {total_assigned}/588 students")
        
        return bus_assignments
    
    def prepare_vrp_data(self):
        """Prepare VRP data with exact assignments"""
        print("\n2. PREPARING VRP DATA:")
        
        # Create assignments
        assignments = self.create_student_assignments()
        
        # Get all unique locations from assignments
        all_locations = set()
        for assignment in assignments:
            for stop in assignment['stops']:
                all_locations.add(stop['name'])
        
        # Add depot
        depot_name = "COLLEGE CAMPUS"
        all_locations.add(depot_name)
        
        self.locations = sorted(list(all_locations))
        n = len(self.locations)
        self.loc_to_idx = {loc: i for i, loc in enumerate(self.locations)}
        depot_idx = self.loc_to_idx[depot_name]
        
        # Create time matrix from pairs data
        self.time_matrix = np.full((n, n), 8.0)  # Default 8 minutes
        np.fill_diagonal(self.time_matrix, 0)
        
        # Fill with actual pair data
        for _, pair in self.pairs_df.iterrows():
            from_loc = pair['from_location']
            to_loc = pair['to_location']
            
            if from_loc in self.loc_to_idx and to_loc in self.loc_to_idx:
                i = self.loc_to_idx[from_loc]
                j = self.loc_to_idx[to_loc]
                time = pair['travel_time_minutes']
                self.time_matrix[i][j] = time
                self.time_matrix[j][i] = time
        
        # Create demand array
        self.demand = np.zeros(n)
        for assignment in assignments:
            for stop in assignment['stops']:
                if stop['name'] in self.loc_to_idx:
                    idx = self.loc_to_idx[stop['name']]
                    self.demand[idx] = stop['students']
        
        self.demand[depot_idx] = 0
        
        print(f"   Locations: {n}")
        print(f"   Total demand: {int(self.demand.sum())}")
        
        # Create VRP data
        self.vrp_data = {
            'time_matrix': (self.time_matrix * 60).astype(int).tolist(),
            'demands': self.demand.astype(int).tolist(),
            'vehicle_capacities': [max(self.target_distribution) + 10] * 15,  # Buffer capacity
            'num_vehicles': 15,
            'depot': depot_idx,
            'locations': self.locations
        }
        
        return self.vrp_data
    
    def create_final_solution(self):
        """Create final solution based on exact assignments"""
        print("\n3. CREATING FINAL SOLUTION:")
        
        routes = []
        total_time = 0
        
        for assignment in self.bus_assignments:
            bus_id = assignment['bus_id']
            
            # Create route stops
            route_stops = [{'location': 'COLLEGE CAMPUS', 'students': 0}]
            
            # Add pickup stops
            for stop in assignment['stops']:
                route_stops.append({
                    'location': stop['name'],
                    'students': stop['students']
                })
            
            # Return to depot
            route_stops.append({'location': 'COLLEGE CAMPUS', 'students': 0})
            
            # Calculate route time
            route_time = 0
            for i in range(len(route_stops) - 1):
                from_loc = route_stops[i]['location']
                to_loc = route_stops[i + 1]['location']
                
                if from_loc in self.loc_to_idx and to_loc in self.loc_to_idx:
                    from_idx = self.loc_to_idx[from_loc]
                    to_idx = self.loc_to_idx[to_loc]
                    route_time += self.time_matrix[from_idx][to_idx]
                else:
                    route_time += 8  # Default
                
                # Add service time
                if route_stops[i + 1]['students'] > 0:
                    route_time += 1
            
            routes.append({
                'bus_id': bus_id,
                'target_students': assignment['target'],
                'actual_students': assignment['actual'],
                'stops': route_stops,
                'pickup_stops': [s for s in route_stops if s['students'] > 0],
                'total_time_minutes': route_time,
                'num_pickup_stops': len(assignment['stops']),
                'meets_target': abs(assignment['target'] - assignment['actual']) <= 3
            })
            
            total_time += route_time
        
        solution_data = {
            'routes': routes,
            'summary': {
                'buses_used': 15,
                'total_students_served': sum(r['actual_students'] for r in routes),
                'avg_route_time': total_time / 15,
                'target_accuracy': sum(1 for r in routes if r['meets_target']),
                'total_variance': sum(abs(r['target_students'] - r['actual_students']) for r in routes)
            }
        }
        
        # Save solution
        with open('final_exact_distribution_solution.json', 'w') as f:
            json.dump(solution_data, f, indent=2)
        
        # Create CSV summary
        route_summary = []
        for route in routes:
            route_summary.append({
                'Bus_ID': route['bus_id'],
                'Target_Students': route['target_students'],
                'Actual_Students': route['actual_students'],
                'Variance': abs(route['target_students'] - route['actual_students']),
                'Pickup_Stops': route['num_pickup_stops'],
                'Time_Minutes': round(route['total_time_minutes'], 1),
                'Meets_Target': route['meets_target']
            })
        
        summary_df = pd.DataFrame(route_summary)
        summary_df.to_csv('final_exact_distribution_summary.csv', index=False)
        
        print(f"   ✅ Created routes for all 15 buses")
        print(f"   ✅ Total students: {solution_data['summary']['total_students_served']}")
        print(f"   ✅ Average time: {solution_data['summary']['avg_route_time']:.1f} minutes")
        print(f"   ✅ Routes meeting target: {solution_data['summary']['target_accuracy']}/15")
        
        return solution_data
    
    def display_results(self, solution_data):
        """Display final results"""
        print("\n" + "="*70)
        print("FINAL EXACT DISTRIBUTION VRP SOLUTION")
        print("="*70)
        
        summary = solution_data['summary']
        print(f"\n📊 SOLUTION SUMMARY:")
        print(f"   All 15 buses used: ✅")
        print(f"   Students served: {summary['total_students_served']}/588 ({summary['total_students_served']/588*100:.1f}%)")
        print(f"   Average route time: {summary['avg_route_time']:.1f} minutes")
        print(f"   Routes meeting target (±3): {summary['target_accuracy']}/15")
        print(f"   Total variance: {summary['total_variance']} students")
        
        print(f"\n🚌 DETAILED ROUTE BREAKDOWN:")
        for route in solution_data['routes']:
            target = route['target_students']
            actual = route['actual_students']
            variance = abs(target - actual)
            status = "✅" if variance <= 3 else "⚠️"
            
            print(f"   {status} Bus {route['bus_id']}: {target}→{actual} (±{variance}), {route['num_pickup_stops']} stops, {route['total_time_minutes']:.1f}min")
            
            # Show pickup stops
            pickup_locations = [s['location'] for s in route['pickup_stops']]
            if len(pickup_locations) <= 4:
                print(f"      Stops: {' → '.join(pickup_locations)}")
            else:
                print(f"      Stops: {' → '.join(pickup_locations[:3])} ... (+{len(pickup_locations)-3} more)")
        
        print(f"\n✅ Solution saved to final_exact_distribution_solution.json")
        print(f"✅ Summary saved to final_exact_distribution_summary.csv")

# Run final solver
solver = FinalExactDistributionSolver()
vrp_data = solver.prepare_vrp_data()
solution = solver.create_final_solution()
solver.display_results(solution)
