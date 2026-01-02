from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import numpy as np
from typing import Dict, List, Tuple, Optional

class RouteOptimizer:
    def __init__(self, optimization_data: Dict):
        self.data = optimization_data
        self.travel_time_matrix = optimization_data['travel_time_matrix']
        self.demands = optimization_data['demands']
        self.bus_capacities = optimization_data['bus_capacities']
        self.num_buses = optimization_data['num_buses']
        self.depot = optimization_data['depot_index']
        
    def create_data_model(self) -> Dict:
        """Create data model for OR-Tools CVRP solver"""
        return {
            'travel_time_matrix': self.travel_time_matrix.tolist(),
            'demands': self.demands,
            'vehicle_capacities': self.bus_capacities,
            'num_vehicles': self.num_buses,
            'depot': self.depot
        }
    
    def travel_time_callback(self, manager, from_index: int, to_index: int) -> int:
        """Travel time callback for OR-Tools"""
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return self.travel_time_matrix[from_node][to_node]
    
    def demand_callback(self, manager, from_index: int) -> int:
        """Demand callback for OR-Tools"""
        from_node = manager.IndexToNode(from_index)
        return self.demands[from_node]
    
    def solve_cvrp(self) -> Optional[Dict]:
        """Solve CVRP using OR-Tools"""
        data = self.create_data_model()
        
        # Create routing index manager
        manager = pywrapcp.RoutingIndexManager(
            len(data['travel_time_matrix']),
            data['num_vehicles'],
            data['depot']
        )
        
        # Create routing model
        routing = pywrapcp.RoutingModel(manager)
        
        # Create travel time callback
        def travel_time_callback_wrapper(from_index, to_index):
            return self.travel_time_callback(manager, from_index, to_index)
        
        transit_callback_index = routing.RegisterTransitCallback(travel_time_callback_wrapper)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Add capacity constraint
        def demand_callback_wrapper(from_index):
            return self.demand_callback(manager, from_index)
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback_wrapper)
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            data['vehicle_capacities'],  # vehicle maximum capacities
            True,  # start cumul to zero
            'Capacity'
        )
        
        # Set search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        search_parameters.time_limit.FromSeconds(30)
        
        # Solve
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            return self.extract_solution(manager, routing, solution)
        return None
    
    def extract_solution(self, manager, routing, solution) -> Dict:
        """Extract solution from OR-Tools solver"""
        routes = {}
        total_travel_time = 0
        total_load = 0
        
        for vehicle_id in range(self.num_buses):
            index = routing.Start(vehicle_id)
            route_travel_time = 0
            route_load = 0
            route_stops = []
            
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                route_load += self.demands[node_index]
                route_stops.append(node_index)
                
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                route_travel_time += routing.GetArcCostForVehicle(
                    previous_index, index, vehicle_id
                )
            
            # Add final stop (depot)
            route_stops.append(manager.IndexToNode(index))
            
            routes[vehicle_id + 1] = { # Use 1-indexed bus ID here
                'stops': route_stops,
                'travel_time': route_travel_time,
                'load': route_load,
                'capacity': self.bus_capacities[vehicle_id]
            }
            
            total_travel_time += route_travel_time
            total_load += route_load
        
        return {
            'routes': routes,
            'total_travel_time': total_travel_time,
            'total_load': total_load,
            'objective': solution.ObjectiveValue()
        }
    
    def optimize_routes(self) -> Dict:
        """Main optimization method"""
        print("Starting route optimization...")
        print(f"Problem size: {len(self.travel_time_matrix)} stops, {self.num_buses} buses")
        
        solution = self.solve_cvrp()
        
        if solution:
            print("✅ Optimization successful!")
            print(f"Total travel time: {solution['total_travel_time']} minutes")
            print(f"Total students: {solution['total_load']}")
            return solution
        else:
            print("❌ No solution found")
            return None
