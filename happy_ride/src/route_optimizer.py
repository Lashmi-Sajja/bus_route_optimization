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
        """Optimize a single route using TSP approach"""
        if len(stops) < 2:
            return None
            
        # Get indices for this route's stops + college
        stop_indices = [self.stop_mapping[stop] for stop in stops if stop in self.stop_mapping]
        college_idx = self.stop_mapping["COLLEGE CAMPUS"]
        all_indices = stop_indices + [college_idx]
        
        # Create route-specific time matrix
        route_matrix = []
        for i in all_indices:
            row = []
            for j in all_indices:
                row.append(self.travel_time_matrix[i][j])
            route_matrix.append(row)
        
        # Solve TSP for this route (depot=first stop, end=college)
        num_locations = len(route_matrix)
        manager = pywrapcp.RoutingIndexManager(num_locations, 1, 0)  # Start at first stop
        routing = pywrapcp.RoutingModel(manager)
        
        def distance_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return route_matrix[from_node][to_node]
        
        transit_callback_index = routing.RegisterTransitCallback(distance_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Force route to end at college (last index)
        college_node_idx = num_locations - 1
        routing.SetFixedCostOfAllVehicles(0)
        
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
                if node < len(stop_indices):
                    route_sequence.append(stops[node])
                elif node == college_node_idx:
                    route_sequence.append("COLLEGE CAMPUS")
                    
                prev_index = index
                index = solution.Value(routing.NextVar(index))
                if not routing.IsEnd(index):
                    total_time += routing.GetArcCostForVehicle(prev_index, index, 0)
            
            # Add final destination if not already added
            if route_sequence[-1] != "COLLEGE CAMPUS":
                route_sequence.append("COLLEGE CAMPUS")
            
            student_count = sum(len(self.students_by_stop.get(stop, [])) for stop in stops)
            
            return {
                'route_id': route_id,
                'optimized_sequence': route_sequence,
                'total_time': total_time,
                'student_count': student_count,
                'capacity': self.bus_capacities[route_id - 1] if route_id <= len(self.bus_capacities) else 50
            }
        
        return None
    
    def optimize_single_route(self, route_id: int, stops: List[str]) -> Optional[Dict]:
        """Optimize a single route using TSP approach"""
        if len(stops) < 2:
            return None
            
        # Get indices for this route's stops
        stop_indices = [self.stop_mapping[stop] for stop in stops if stop in self.stop_mapping]
        college_idx = self.stop_mapping["COLLEGE CAMPUS"]
        
        # Create route-specific time matrix
        route_matrix = []
        for i in stop_indices + [college_idx]:
            row = []
            for j in stop_indices + [college_idx]:
                row.append(self.travel_time_matrix[i][j])
            route_matrix.append(row)
        
        # Solve TSP for this route
        manager = pywrapcp.RoutingIndexManager(len(route_matrix), 1, 0)
        routing = pywrapcp.RoutingModel(manager)
        
        def distance_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return route_matrix[from_node][to_node]
        
        transit_callback_index = routing.RegisterTransitCallback(distance_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Set end point to college
        routing.SetFixedCostOfAllVehicles(0)
        routing.AddDisjunction([manager.NodeToIndex(len(stop_indices))], 0)
        
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        search_parameters.time_limit.FromSeconds(30)
        
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            # Extract optimized sequence
            index = routing.Start(0)
            route_sequence = []
            total_time = 0
            
            while not routing.IsEnd(index):
                node = manager.IndexToNode(index)
                if node < len(stop_indices):
                    route_sequence.append(stops[node])
                prev_index = index
                index = solution.Value(routing.NextVar(index))
                total_time += routing.GetArcCostForVehicle(prev_index, index, 0)
            
            route_sequence.append("COLLEGE CAMPUS")
            
            return {
                'route_id': route_id,
                'optimized_sequence': route_sequence,
                'total_time': total_time,
                'student_count': sum(len(self.students_by_stop.get(stop, [])) for stop in stops)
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
