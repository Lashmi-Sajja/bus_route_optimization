from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import json
import numpy as np
import pandas as pd

class ORToolsVRPSolver:
    def __init__(self):
        print("PHASE 2: OR-TOOLS VRP IMPLEMENTATION")
        print("=" * 40)
        
        # Load processed data
        with open('vrp_data_structure.json', 'r') as f:
            self.data = json.load(f)
        
        print(f"Loaded data: {len(self.data['locations'])} locations, {self.data['num_vehicles']} vehicles")
        
    def create_data_model(self):
        """Create the data model for the VRP"""
        return self.data
    
    def time_callback(self, manager, routing, data):
        """Create callback for travel time between locations"""
        def time_evaluator(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return int(data['time_matrix'][from_node][to_node] * 60)  # Convert to seconds
        return time_evaluator
    
    def demand_callback(self, manager, data):
        """Create callback for node demands"""
        def demand_evaluator(from_index):
            from_node = manager.IndexToNode(from_index)
            return data['demands'][from_node]
        return demand_evaluator
    
    def solve_vrp(self):
        """Solve the VRP problem"""
        print("\n1. SETTING UP OR-TOOLS MODEL:")
        
        data = self.create_data_model()
        
        # Create routing index manager
        manager = pywrapcp.RoutingIndexManager(
            len(data['time_matrix']), 
            data['num_vehicles'], 
            data['depot']
        )
        
        # Create routing model
        routing = pywrapcp.RoutingModel(manager)
        
        print(f"   ✅ Created routing model with {len(data['time_matrix'])} nodes")
        
        # Create time callback
        time_evaluator = self.time_callback(manager, routing, data)
        transit_callback_index = routing.RegisterTransitCallback(time_evaluator)
        
        # Set cost of travel (minimize time)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        print("   ✅ Set time-based objective function")
        
        # Add capacity constraints
        demand_evaluator = self.demand_callback(manager, data)
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_evaluator)
        
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            data['vehicle_capacities'],  # vehicle maximum capacities
            True,  # start cumul to zero
            'Capacity'
        )
        
        print("   ✅ Added capacity constraints (50 students per bus)")
        
        # Add time constraints (90 minutes max)
        routing.AddDimension(
            transit_callback_index,
            30 * 60,  # 30 minutes slack
            data['max_route_time'],  # 90 minutes maximum
            False,  # Don't force start cumul to zero
            'Time'
        )
        time_dimension = routing.GetDimensionOrDie('Time')
        time_dimension.SetGlobalSpanCostCoefficient(100)
        
        print("   ✅ Added time constraints (90 minutes max per route)")
        
        # Set search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        search_parameters.time_limit.FromSeconds(300)  # 5 minutes max
        
        print("   ✅ Configured search parameters (5 min time limit)")
        
        print("\n2. SOLVING VRP PROBLEM:")
        print("   This may take a few minutes...")
        
        # Solve the problem
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            print("   ✅ Solution found!")
            return self.process_solution(data, manager, routing, solution)
        else:
            print("   ❌ No solution found!")
            return None
    
    def process_solution(self, data, manager, routing, solution):
        """Process and display the solution"""
        print("\n3. PROCESSING SOLUTION:")
        
        total_time = 0
        total_students = 0
        routes = []
        
        for vehicle_id in range(data['num_vehicles']):
            index = routing.Start(vehicle_id)
            route_time = 0
            route_students = 0
            route_stops = []
            
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                location = data['locations'][node_index]
                demand = data['demands'][node_index]
                
                route_stops.append({
                    'location': location,
                    'students': demand,
                    'index': node_index
                })
                
                route_students += demand
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
            # Add final depot
            final_node = manager.IndexToNode(index)
            route_stops.append({
                'location': data['locations'][final_node],
                'students': 0,
                'index': final_node
            })
            
            if len(route_stops) > 2:  # More than just start and end depot
                routes.append({
                    'vehicle_id': vehicle_id + 1,
                    'stops': route_stops,
                    'total_time_minutes': route_time / 60,
                    'total_students': route_students,
                    'num_stops': len(route_stops) - 1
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
                'avg_route_time': (total_time / 60) / len(routes) if routes else 0,
                'vehicles_used': len(routes)
            }
        }
        
        with open('vrp_solution.json', 'w') as f:
            json.dump(solution_data, f, indent=2)
        
        # Create route summary
        route_summary = []
        for route in routes:
            route_summary.append({
                'Route': route['vehicle_id'],
                'Stops': route['num_stops'],
                'Students': route['total_students'],
                'Time_Minutes': round(route['total_time_minutes'], 1)
            })
        
        summary_df = pd.DataFrame(route_summary)
        summary_df.to_csv('vrp_route_summary.csv', index=False)
        
        print(f"   ✅ Generated {len(routes)} optimized routes")
        print(f"   ✅ Total students served: {total_students}")
        print(f"   ✅ Average route time: {(total_time/60)/len(routes):.1f} minutes")
        print(f"   ✅ Saved solution to vrp_solution.json")
        
        return solution_data
    
    def display_results(self, solution_data):
        """Display optimization results"""
        print("\n" + "="*50)
        print("OPTIMIZATION RESULTS")
        print("="*50)
        
        summary = solution_data['summary']
        print(f"Routes generated: {summary['total_routes']}")
        print(f"Students served: {summary['total_students']}")
        print(f"Total time: {summary['total_time_minutes']:.1f} minutes")
        print(f"Average route time: {summary['avg_route_time']:.1f} minutes")
        print(f"Vehicles used: {summary['vehicles_used']}/15")
        
        print(f"\nROUTE BREAKDOWN:")
        for route in solution_data['routes']:
            print(f"Route {route['vehicle_id']}: {route['num_stops']} stops, {route['total_students']} students, {route['total_time_minutes']:.1f} min")
        
        print(f"\nREADY FOR PHASE 3: SOLUTION VALIDATION")

# Run the solver
solver = ORToolsVRPSolver()
solution = solver.solve_vrp()
if solution:
    solver.display_results(solution)
