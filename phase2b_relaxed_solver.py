from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import json
import pandas as pd

class RelaxedVRPSolver:
    def __init__(self):
        print("PHASE 2B: RELAXED VRP SOLVER")
        print("=" * 40)
        
        with open('vrp_data_structure.json', 'r') as f:
            self.data = json.load(f)
        
        # Only use locations with students (reduce problem size)
        self.filter_locations_with_demand()
        
    def filter_locations_with_demand(self):
        """Filter to only locations with student demand"""
        locations_with_demand = []
        demands_filtered = []
        
        # Always include depot
        depot_idx = self.data['depot']
        locations_with_demand.append(self.data['locations'][depot_idx])
        demands_filtered.append(0)  # Depot has no demand
        
        # Add locations with students
        for i, demand in enumerate(self.data['demands']):
            if demand > 0 and i != depot_idx:
                locations_with_demand.append(self.data['locations'][i])
                demands_filtered.append(demand)
        
        # Create filtered matrices
        n = len(locations_with_demand)
        filtered_time_matrix = [[0] * n for _ in range(n)]
        
        # Map old indices to new indices
        old_to_new = {depot_idx: 0}
        new_idx = 1
        for i, demand in enumerate(self.data['demands']):
            if demand > 0 and i != depot_idx:
                old_to_new[i] = new_idx
                new_idx += 1
        
        # Fill filtered matrix
        for old_i, new_i in old_to_new.items():
            for old_j, new_j in old_to_new.items():
                filtered_time_matrix[new_i][new_j] = self.data['time_matrix'][old_i][old_j]
        
        # Update data
        self.filtered_data = {
            'time_matrix': filtered_time_matrix,
            'demands': demands_filtered,
            'vehicle_capacities': [80] * 15,  # Increased capacity
            'num_vehicles': 15,
            'depot': 0,  # Depot is now at index 0
            'locations': locations_with_demand,
            'max_route_time': 150 * 60,  # Relaxed to 150 minutes
        }
        
        print(f"   Filtered to {len(locations_with_demand)} locations with demand")
        print(f"   Total students: {sum(demands_filtered)}")
        
    def solve_relaxed_vrp(self):
        """Solve with relaxed constraints"""
        print("\n1. SOLVING RELAXED VRP:")
        
        data = self.filtered_data
        
        # Create manager and routing
        manager = pywrapcp.RoutingIndexManager(
            len(data['time_matrix']), 
            data['num_vehicles'], 
            data['depot']
        )
        routing = pywrapcp.RoutingModel(manager)
        
        # Time callback
        def time_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return int(data['time_matrix'][from_node][to_node] * 60)
        
        transit_callback_index = routing.RegisterTransitCallback(time_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Demand callback
        def demand_callback(from_index):
            from_node = manager.IndexToNode(from_index)
            return data['demands'][from_node]
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        
        # Add capacity constraint
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,
            data['vehicle_capacities'],
            True,
            'Capacity'
        )
        
        # Add time constraint (relaxed)
        routing.AddDimension(
            transit_callback_index,
            60 * 60,  # 60 minutes slack
            data['max_route_time'],
            False,
            'Time'
        )
        
        # Search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.SAVINGS
        )
        search_parameters.time_limit.FromSeconds(180)  # 3 minutes
        
        print("   Solving with relaxed constraints...")
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            print("   ✅ Relaxed solution found!")
            return self.process_relaxed_solution(data, manager, routing, solution)
        else:
            print("   ❌ Even relaxed solution failed!")
            return None
    
    def process_relaxed_solution(self, data, manager, routing, solution):
        """Process the relaxed solution"""
        print("\n2. PROCESSING RELAXED SOLUTION:")
        
        routes = []
        total_time = 0
        total_students = 0
        
        for vehicle_id in range(data['num_vehicles']):
            index = routing.Start(vehicle_id)
            route_stops = []
            route_time = 0
            route_students = 0
            
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                location = data['locations'][node_index]
                demand = data['demands'][node_index]
                
                if demand > 0:  # Only include stops with students
                    route_stops.append({
                        'location': location,
                        'students': demand
                    })
                    route_students += demand
                
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
            if route_stops:  # Only include routes with students
                routes.append({
                    'route_id': vehicle_id + 1,
                    'stops': route_stops,
                    'total_time_minutes': route_time / 60,
                    'total_students': route_students,
                    'num_stops': len(route_stops)
                })
                
                total_time += route_time
                total_students += route_students
        
        # Save solution
        solution_data = {
            'routes': routes,
            'summary': {
                'total_routes': len(routes),
                'total_time_minutes': total_time / 60,
                'total_students': total_students,
                'avg_route_time': (total_time / 60) / len(routes) if routes else 0
            }
        }
        
        with open('vrp_relaxed_solution.json', 'w') as f:
            json.dump(solution_data, f, indent=2)
        
        print(f"   ✅ Generated {len(routes)} routes")
        print(f"   ✅ Served {total_students} students")
        print(f"   ✅ Average route time: {(total_time/60)/len(routes):.1f} minutes")
        
        return solution_data
    
    def display_results(self, solution_data):
        """Display results"""
        print("\n" + "="*50)
        print("RELAXED VRP RESULTS")
        print("="*50)
        
        summary = solution_data['summary']
        print(f"Routes: {summary['total_routes']}")
        print(f"Students: {summary['total_students']}")
        print(f"Avg time: {summary['avg_route_time']:.1f} minutes")
        
        for route in solution_data['routes'][:5]:  # Show first 5 routes
            stops = [stop['location'] for stop in route['stops']]
            print(f"Route {route['route_id']}: {route['total_students']} students, {route['total_time_minutes']:.1f}min")
            print(f"  Stops: {' -> '.join(stops[:3])}{'...' if len(stops) > 3 else ''}")

# Run relaxed solver
solver = RelaxedVRPSolver()
solution = solver.solve_relaxed_vrp()
if solution:
    solver.display_results(solution)
