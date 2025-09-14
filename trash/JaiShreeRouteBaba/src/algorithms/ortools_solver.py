from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
from typing import List

from ..models.models import Stop, Bus, Route, Solution
from ..config import Config


class CVRPSolver:
    def __init__(self, stops: List[Stop], buses: List[Bus], distance_matrix: List[List[float]]):
        self.stops = stops
        self.buses = buses
        self.distance_matrix = distance_matrix
        self.depot_index = 0
    
    def solve(self) -> Solution:
        """Solve CVRP using OR-Tools"""
        # Create routing model
        manager = pywrapcp.RoutingIndexManager(
            len(self.distance_matrix), 
            len(self.buses), 
            self.depot_index
        )
        routing = pywrapcp.RoutingModel(manager)
        
        # Distance callback
        def distance_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return int(self.distance_matrix[from_node][to_node] * Config.DISTANCE_PRECISION_FACTOR)
        
        transit_callback_index = routing.RegisterTransitCallback(distance_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Capacity constraint
        demands = [0] + [stop.demand for stop in self.stops]  # Depot has 0 demand
        
        def demand_callback(from_index):
            from_node = manager.IndexToNode(from_index)
            return demands[from_node]
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            [bus.capacity for bus in self.buses],  # vehicle maximum capacities
            True,  # start cumul to zero
            'Capacity'
        )
        
        # Search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.time_limit.seconds = Config.TIME_LIMIT_SECONDS
        
        # Solve
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            return self._extract_solution(manager, routing, solution)
        else:
            status = routing.status()
            status_names = {
                0: "ROUTING_NOT_SOLVED",
                1: "ROUTING_SUCCESS", 
                2: "ROUTING_PARTIAL_SUCCESS_LOCAL_OPTIMUM_NOT_REACHED",
                3: "ROUTING_PARTIAL_SUCCESS_LOCAL_OPTIMUM_REACHED",
                4: "ROUTING_FAIL",
                5: "ROUTING_FAIL_TIMEOUT",
                6: "ROUTING_INVALID"
            }
            print(f"Solver failed with status: {status_names.get(status, f'UNKNOWN({status})')}")
            return Solution(routes=[], total_distance=0.0, total_buses_used=0)
    
    def _extract_solution(self, manager, routing, solution) -> Solution:
        """Extract solution from OR-Tools result"""
        routes = []
        total_distance = 0
        
        for vehicle_id in range(len(self.buses)):
            index = routing.Start(vehicle_id)
            route_stops = []
            route_distance = 0
            route_demand = 0
            
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                if node_index != self.depot_index:  # Skip depot
                    # Add bounds checking for stop indexing
                    stop_index = node_index - 1  # Adjust for depot offset
                    if 0 <= stop_index < len(self.stops):
                        stop = self.stops[stop_index]
                        route_stops.append(stop)
                        route_demand += stop.demand
                    else:
                        print(f"Error: Invalid stop index {stop_index} for node {node_index}")
                
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                route_distance += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
            if route_stops:  # Only add non-empty routes
                # Convert scaled distance back to actual km
                actual_route_distance = route_distance / Config.DISTANCE_PRECISION_FACTOR
                
                # Validate distance is reasonable for city routing
                if actual_route_distance > 200:
                    print(f"Warning: Route {vehicle_id} distance {actual_route_distance:.2f}km exceeds 200km limit")
                elif actual_route_distance < 0:
                    print(f"Error: Route {vehicle_id} has negative distance {actual_route_distance:.2f}km")
                    actual_route_distance = 0
                
                route = Route(
                    bus_id=vehicle_id,
                    stops=route_stops,
                    total_distance=actual_route_distance,
                    total_demand=route_demand
                )
                routes.append(route)
                total_distance += actual_route_distance
        
        # Final validation of total solution
        if total_distance > 5000:  # Sanity check for city routing
            print(f"Warning: Total distance {total_distance:.2f}km seems excessive for city routing")
        elif total_distance < 10:  # Too small for realistic routing
            print(f"Warning: Total distance {total_distance:.2f}km seems too small")
        
        print(f"✅ Solution extracted: {len(routes)} routes, {total_distance:.2f}km total")
        
        return Solution(
            routes=routes,
            total_distance=total_distance,
            total_buses_used=len(routes)
        )
