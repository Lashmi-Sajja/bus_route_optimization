from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import numpy as np
from typing import Dict, List, Tuple, Optional

class RouteOptimizer:
    def __init__(self, optimization_data: Dict):
        self.data = optimization_data
        self.travel_time_matrix = optimization_data['travel_time_matrix']
        self.stop_mapping = optimization_data['stop_mapping']
        self.existing_routes = optimization_data['existing_routes']
        self.students_by_stop = optimization_data['students_by_stop']
        self.bus_capacities = optimization_data['bus_capacities']
        
    def optimize_single_route(self, route_id: int, stops: List[str]) -> Optional[Dict]:
        """Optimize single open route: first student stop → other stops → college"""
        if len(stops) < 1:
            return None
            
        # Filter to only stops with students (ignore depot/waypoints)
        student_stops = [stop for stop in stops if stop in self.students_by_stop and self.students_by_stop[stop]]
        
        if len(student_stops) == 0:
            return None
            
        # Get indices for student stops + college
        stop_indices = [self.stop_mapping[stop] for stop in student_stops if stop in self.stop_mapping]
        college_idx = self.stop_mapping["COLLEGE CAMPUS"]
        all_indices = stop_indices + [college_idx]
        
        # Create route-specific time matrix
        route_matrix = []
        for i in all_indices:
            row = []
            for j in all_indices:
                row.append(self.travel_time_matrix[i][j])
            route_matrix.append(row)
        
        # Open route: start=first student stop, end=college
        num_locations = len(route_matrix)
        start_node = 0  # First student stop
        end_node = num_locations - 1  # College
        
        manager = pywrapcp.RoutingIndexManager(num_locations, 1, start_node)
        routing = pywrapcp.RoutingModel(manager)
        
        def distance_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return route_matrix[from_node][to_node]
        
        transit_callback_index = routing.RegisterTransitCallback(distance_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Add capacity constraint
        def demand_callback(from_index):
            from_node = manager.IndexToNode(from_index)
            if from_node == end_node:  # College has no demand
                return 0
            elif from_node < len(student_stops):
                stop_name = student_stops[from_node]
                return len(self.students_by_stop.get(stop_name, []))
            return 0
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        bus_capacity = self.bus_capacities[route_id - 1] if route_id <= len(self.bus_capacities) else 50
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            [bus_capacity],  # vehicle maximum capacities
            True,  # start cumul to zero
            'Capacity'
        )
        
        # Force route to end at college
        routing.SetFixedCostOfAllVehicles(0)
        college_index = manager.NodeToIndex(end_node)
        routing.SetAllowedVehiclesForIndex([0], college_index)
        
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        search_parameters.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        search_parameters.time_limit.FromSeconds(30)
        
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            # Extract optimized sequence
            index = routing.Start(0)
            route_sequence = []
            total_time = 0
            
            while not routing.IsEnd(index):
                node = manager.IndexToNode(index)
                if node == end_node:
                    route_sequence.append("COLLEGE CAMPUS")
                elif node < len(student_stops):
                    route_sequence.append(student_stops[node])
                
                prev_index = index
                index = solution.Value(routing.NextVar(index))
                if not routing.IsEnd(index):
                    total_time += routing.GetArcCostForVehicle(prev_index, index, 0)
            
            # Ensure college is at the end
            if route_sequence[-1] != "COLLEGE CAMPUS":
                route_sequence.append("COLLEGE CAMPUS")
            
            student_count = sum(len(self.students_by_stop.get(stop, [])) for stop in student_stops)
            
            return {
                'route_id': route_id,
                'optimized_sequence': route_sequence,
                'total_time': total_time,
                'student_count': student_count,
                'capacity': self.bus_capacities[route_id - 1] if route_id <= len(self.bus_capacities) else 50
            }
        
        return None
    
    def optimize_routes(self) -> Dict:
        """Optimize all routes individually"""
        print("Starting individual route optimization...")
        
        optimized_routes = {}
        total_time = 0
        
        for route_id, stops in self.existing_routes.items():
            print(f"Optimizing Route {route_id} with {len(stops)} stops...")
            
            result = self.optimize_single_route(route_id, stops)
            if result:
                optimized_routes[route_id] = result
                total_time += result['total_time']
                print(f"Route {route_id}: {result['total_time']} minutes")
            else:
                print(f"Route {route_id}: Optimization failed")
        
        return {
            'routes': optimized_routes,
            'total_system_time': total_time,
            'routes_optimized': len(optimized_routes)
        }
