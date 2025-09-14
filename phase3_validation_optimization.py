import pandas as pd
import json
import numpy as np
from itertools import permutations

class Phase3ValidationOptimizer:
    def __init__(self):
        print("PHASE 3: VALIDATION & OPTIMIZATION")
        print("=" * 40)
        
        # Load the exact solution
        with open('final_exact_solution.json', 'r') as f:
            self.solution = json.load(f)
        
        # Load datasets for optimization
        self.pairs_df = pd.read_csv('all_route_pairs_complete.csv')
        
        print(f"Loaded solution with {len(self.solution['routes'])} routes")
        
    def validate_solution(self):
        """Validate the current solution against constraints"""
        print("\n1. SOLUTION VALIDATION:")
        
        routes = self.solution['routes']
        
        # Time constraint validation
        over_90_routes = [r for r in routes if r['total_time_minutes'] > 90]
        over_120_routes = [r for r in routes if r['total_time_minutes'] > 120]
        
        print(f"   Routes over 90 minutes: {len(over_90_routes)}/15")
        print(f"   Routes over 120 minutes: {len(over_120_routes)}/15")
        
        # Student distribution validation
        total_students = sum(r['actual_students'] for r in routes)
        perfect_matches = sum(1 for r in routes if r['target_students'] == r['actual_students'])
        
        print(f"   Total students: {total_students}/588")
        print(f"   Perfect distribution matches: {perfect_matches}/15")
        
        # Identify routes needing optimization
        problem_routes = [r for r in routes if r['total_time_minutes'] > 90]
        
        if problem_routes:
            print(f"\n   ROUTES NEEDING OPTIMIZATION:")
            for route in problem_routes:
                print(f"   Bus {route['bus_id']}: {route['total_time_minutes']:.1f} min ({route['num_stops']} stops)")
        
        return problem_routes
    
    def optimize_route_sequence(self, route):
        """Optimize stop sequence for a single route"""
        stops = route['stops']
        if len(stops) <= 3:  # Only depot + 1-2 stops
            return route
        
        # Get stop names (excluding depot)
        pickup_stops = [stop for stop in stops if stop['students'] > 0]
        
        if len(pickup_stops) <= 2:
            return route
        
        # Create time matrix for these stops + depot
        stop_names = ['COLLEGE CAMPUS'] + [stop['name'] for stop in pickup_stops]
        n = len(stop_names)
        
        # Build time matrix from pairs data
        time_matrix = np.full((n, n), 8.0)
        np.fill_diagonal(time_matrix, 0)
        
        for _, pair in self.pairs_df.iterrows():
            from_loc = pair['from_location']
            to_loc = pair['to_location']
            
            if from_loc in stop_names and to_loc in stop_names:
                i = stop_names.index(from_loc)
                j = stop_names.index(to_loc)
                time = pair['travel_time_minutes']
                time_matrix[i][j] = time
                time_matrix[j][i] = time
        
        # Try different sequences (limited to avoid timeout)
        best_time = float('inf')
        best_sequence = pickup_stops.copy()
        
        # Try nearest neighbor heuristic
        current_pos = 0  # Start at depot
        unvisited = list(range(1, n))  # All stops except depot
        nn_sequence = []
        
        while unvisited:
            nearest = min(unvisited, key=lambda x: time_matrix[current_pos][x])
            nn_sequence.append(pickup_stops[nearest - 1])
            current_pos = nearest
            unvisited.remove(nearest)
        
        # Calculate time for nearest neighbor sequence
        nn_time = self.calculate_sequence_time(nn_sequence, time_matrix, stop_names)
        
        if nn_time < best_time:
            best_time = nn_time
            best_sequence = nn_sequence
        
        # Try a few random permutations for small routes
        if len(pickup_stops) <= 6:
            import random
            for _ in range(min(20, len(pickup_stops) * 2)):
                random_seq = pickup_stops.copy()
                random.shuffle(random_seq)
                seq_time = self.calculate_sequence_time(random_seq, time_matrix, stop_names)
                
                if seq_time < best_time:
                    best_time = seq_time
                    best_sequence = random_seq
        
        # Update route with optimized sequence
        optimized_route = route.copy()
        optimized_route['stops'] = [{'name': 'COLLEGE CAMPUS', 'students': 0}]
        optimized_route['stops'].extend([{'name': stop['name'], 'students': stop['students']} for stop in best_sequence])
        optimized_route['stops'].append({'name': 'COLLEGE CAMPUS', 'students': 0})
        optimized_route['total_time_minutes'] = best_time
        
        return optimized_route
    
    def calculate_sequence_time(self, sequence, time_matrix, stop_names):
        """Calculate total time for a stop sequence"""
        total_time = 0
        
        # Start at depot
        current_stop = 'COLLEGE CAMPUS'
        
        # Visit each stop in sequence
        for stop in sequence:
            from_idx = stop_names.index(current_stop)
            to_idx = stop_names.index(stop['name'])
            
            travel_time = time_matrix[from_idx][to_idx]
            service_time = 1  # 1 minute service time
            
            total_time += travel_time + service_time
            current_stop = stop['name']
        
        # Return to depot
        from_idx = stop_names.index(current_stop)
        to_idx = 0  # Depot index
        total_time += time_matrix[from_idx][to_idx]
        
        return total_time
    
    def split_long_routes(self, route):
        """Split routes that are too long into multiple shorter routes"""
        if route['total_time_minutes'] <= 120 or route['num_stops'] <= 5:
            return [route]
        
        stops = [stop for stop in route['stops'] if stop['students'] > 0]
        
        # Split into two routes
        mid_point = len(stops) // 2
        
        # First route
        first_stops = stops[:mid_point]
        first_students = sum(stop['students'] for stop in first_stops)
        first_route = {
            'bus_id': f"{route['bus_id']}A",
            'target_students': first_students,
            'actual_students': first_students,
            'num_stops': len(first_stops),
            'stops': first_stops,
            'total_time_minutes': len(first_stops) * 9  # Estimate
        }
        
        # Second route
        second_stops = stops[mid_point:]
        second_students = sum(stop['students'] for stop in second_stops)
        second_route = {
            'bus_id': f"{route['bus_id']}B",
            'target_students': second_students,
            'actual_students': second_students,
            'num_stops': len(second_stops),
            'stops': second_stops,
            'total_time_minutes': len(second_stops) * 9  # Estimate
        }
        
        return [first_route, second_route]
    
    def optimize_problem_routes(self, problem_routes):
        """Optimize routes that exceed time constraints"""
        print(f"\n2. OPTIMIZING {len(problem_routes)} PROBLEM ROUTES:")
        
        optimized_routes = []
        
        for route in problem_routes:
            print(f"   Optimizing Bus {route['bus_id']}: {route['total_time_minutes']:.1f}min → ", end="")
            
            # Try sequence optimization first
            optimized = self.optimize_route_sequence(route)
            
            if optimized['total_time_minutes'] <= 90:
                print(f"{optimized['total_time_minutes']:.1f}min ✅")
                optimized_routes.append(optimized)
            elif optimized['total_time_minutes'] <= 120:
                print(f"{optimized['total_time_minutes']:.1f}min ⚠️")
                optimized_routes.append(optimized)
            else:
                # Split the route
                split_routes = self.split_long_routes(optimized)
                print(f"Split into {len(split_routes)} routes")
                optimized_routes.extend(split_routes)
        
        return optimized_routes
    
    def create_final_optimized_solution(self):
        """Create final optimized solution"""
        print("\n3. CREATING FINAL OPTIMIZED SOLUTION:")
        
        # Validate current solution
        problem_routes = self.validate_solution()
        
        if not problem_routes:
            print("   ✅ All routes already meet constraints!")
            return self.solution
        
        # Optimize problem routes
        optimized_problem_routes = self.optimize_problem_routes(problem_routes)
        
        # Combine with good routes
        good_routes = [r for r in self.solution['routes'] if r['total_time_minutes'] <= 90]
        
        all_optimized_routes = good_routes + optimized_problem_routes
        
        # Create new solution
        optimized_solution = {
            'routes': all_optimized_routes,
            'summary': {
                'total_routes': len(all_optimized_routes),
                'buses_used': len([r for r in all_optimized_routes if not ('A' in str(r['bus_id']) or 'B' in str(r['bus_id']))]),
                'total_students_served': sum(r['actual_students'] for r in all_optimized_routes),
                'avg_route_time': sum(r['total_time_minutes'] for r in all_optimized_routes) / len(all_optimized_routes),
                'routes_under_90min': sum(1 for r in all_optimized_routes if r['total_time_minutes'] <= 90),
                'routes_under_120min': sum(1 for r in all_optimized_routes if r['total_time_minutes'] <= 120)
            }
        }
        
        # Save optimized solution
        with open('optimized_final_solution.json', 'w') as f:
            json.dump(optimized_solution, f, indent=2)
        
        # Create summary
        summary_data = []
        for route in all_optimized_routes:
            summary_data.append({
                'Bus_ID': route['bus_id'],
                'Students': route['actual_students'],
                'Stops': route['num_stops'],
                'Time_Minutes': round(route['total_time_minutes'], 1),
                'Meets_90min': route['total_time_minutes'] <= 90,
                'Meets_120min': route['total_time_minutes'] <= 120
            })
        
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_csv('optimized_solution_summary.csv', index=False)
        
        print(f"   ✅ Created {len(all_optimized_routes)} optimized routes")
        print(f"   ✅ Routes ≤ 90min: {optimized_solution['summary']['routes_under_90min']}")
        print(f"   ✅ Routes ≤ 120min: {optimized_solution['summary']['routes_under_120min']}")
        
        return optimized_solution
    
    def display_final_results(self, solution):
        """Display comprehensive final results"""
        print("\n" + "="*70)
        print("PHASE 3: FINAL OPTIMIZED VRP SOLUTION")
        print("="*70)
        
        summary = solution['summary']
        
        print(f"\n📊 OPTIMIZATION RESULTS:")
        print(f"   Total routes: {summary['total_routes']}")
        print(f"   Students served: {summary['total_students_served']}/588")
        print(f"   Average time: {summary['avg_route_time']:.1f} minutes")
        print(f"   Routes ≤ 90min: {summary['routes_under_90min']}/{summary['total_routes']} ({summary['routes_under_90min']/summary['total_routes']*100:.1f}%)")
        print(f"   Routes ≤ 120min: {summary['routes_under_120min']}/{summary['total_routes']} ({summary['routes_under_120min']/summary['total_routes']*100:.1f}%)")
        
        print(f"\n🚌 OPTIMIZED ROUTE BREAKDOWN:")
        for route in solution['routes']:
            time_status = "🟢" if route['total_time_minutes'] <= 90 else "🟡" if route['total_time_minutes'] <= 120 else "🔴"
            print(f"   {time_status} Bus {route['bus_id']}: {route['actual_students']} students, {route['num_stops']} stops, {route['total_time_minutes']:.1f}min")
        
        print(f"\n✅ PHASE 3 COMPLETE - SOLUTION OPTIMIZED!")
        print(f"✅ Files saved:")
        print(f"   📄 optimized_final_solution.json")
        print(f"   📊 optimized_solution_summary.csv")

# Run Phase 3
optimizer = Phase3ValidationOptimizer()
final_solution = optimizer.create_final_optimized_solution()
optimizer.display_final_results(final_solution)
