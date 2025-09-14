#!/usr/bin/env python3
"""
OR-Tools VRP Solver for 2-Bus Route Optimization
Member 3 Implementation - Framework Ready for Data Integration
"""

from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import json
import math

class BusRouteOptimizer:
    def __init__(self):
        self.data = {}
        self.manager = None
        self.routing = None
        
    def create_data_model(self, time_matrix, student_demands, depot_index=0):
        """Create data model for VRP solver"""
        self.data['time_matrix'] = time_matrix
        self.data['demands'] = student_demands
        self.data['vehicle_capacities'] = [35, 33]  # Bus 1: Route 1, Bus 2: Route 2
        self.data['num_vehicles'] = 2
        self.data['depot'] = depot_index  # COLLEGE CAMPUS
        return self.data
    
    def setup_capacity_constraints(self, routing, manager):
        """Add capacity constraints for student limits"""
        def demand_callback(from_index):
            from_node = manager.IndexToNode(from_index)
            return self.data['demands'][from_node]
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            self.data['vehicle_capacities'],  # vehicle maximum capacities
            True,  # start cumul to zero
            'Capacity')
    
    def setup_time_constraints(self, routing, manager):
        """Add time/distance constraints"""
        def time_callback(from_index, to_index):
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return self.data['time_matrix'][from_node][to_node]
        
        transit_callback_index = routing.RegisterTransitCallback(time_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Add time dimension
        dimension_name = 'Time'
        routing.AddDimension(
            transit_callback_index,
            30,  # allow waiting time
            180,  # maximum time per vehicle (3 hours)
            False,  # Don't force start cumul to zero
            dimension_name)
        time_dimension = routing.GetDimensionOrDie(dimension_name)
        time_dimension.SetGlobalSpanCostCoefficient(100)
    
    def setup_depot_constraints(self, routing):
        """Ensure all vehicles start and end at depot (COLLEGE CAMPUS)"""
        for vehicle_id in range(self.data['num_vehicles']):
            routing.SetFixedCostOfVehicle(1000, vehicle_id)
    
    def solve_vrp(self, time_matrix, student_demands, stop_names=None):
        """Main solver function"""
        # Create data model
        self.create_data_model(time_matrix, student_demands)
        
        # Create routing index manager
        self.manager = pywrapcp.RoutingIndexManager(
            len(self.data['time_matrix']),
            self.data['num_vehicles'],
            self.data['depot'])
        
        # Create routing model
        self.routing = pywrapcp.RoutingModel(self.manager)
        
        # Setup constraints
        self.setup_capacity_constraints(self.routing, self.manager)
        self.setup_time_constraints(self.routing, self.manager)
        self.setup_depot_constraints(self.routing)
        
        # Set search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC)
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH)
        search_parameters.time_limit.FromSeconds(30)
        
        # Solve
        solution = self.routing.SolveWithParameters(search_parameters)
        
        if solution:
            return self.format_solution(solution, stop_names)
        else:
            return {"error": "No solution found"}
    
    def format_solution(self, solution, stop_names=None):
        """Format solution for output"""
        result = {
            "total_time": solution.ObjectiveValue(),
            "routes": [],
            "student_assignments": {}
        }
        
        for vehicle_id in range(self.data['num_vehicles']):
            index = self.routing.Start(vehicle_id)
            route = []
            route_load = 0
            route_time = 0
            
            while not self.routing.IsEnd(index):
                node_index = self.manager.IndexToNode(index)
                route_load += self.data['demands'][node_index]
                
                stop_info = {
                    "stop_index": node_index,
                    "stop_name": stop_names[node_index] if stop_names else f"Stop_{node_index}",
                    "students": self.data['demands'][node_index],
                    "cumulative_load": route_load
                }
                route.append(stop_info)
                
                previous_index = index
                index = solution.Value(self.routing.NextVar(index))
                route_time += self.routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
            # Add final depot
            final_node = self.manager.IndexToNode(index)
            route.append({
                "stop_index": final_node,
                "stop_name": stop_names[final_node] if stop_names else "COLLEGE CAMPUS",
                "students": 0,
                "cumulative_load": route_load
            })
            
            result["routes"].append({
                "bus_id": vehicle_id + 1,
                "route_name": f"Route_{vehicle_id + 1}",
                "total_students": route_load,
                "total_time": route_time,
                "capacity_utilization": f"{route_load}/{self.data['vehicle_capacities'][vehicle_id]}",
                "stops": route
            })
        
        return result

def test_framework():
    """Test function with dummy data - will be replaced with real data"""
    print("Testing OR-Tools VRP Framework...")
    
    # Dummy data for testing
    dummy_time_matrix = [
        [0, 10, 15, 20],
        [10, 0, 35, 25],
        [15, 35, 0, 30],
        [20, 25, 30, 0]
    ]
    
    dummy_demands = [0, 15, 18, 12]  # Depot has 0 demand
    dummy_stops = ["COLLEGE CAMPUS", "MIYAPUR", "HAFEEZPET", "KONDAPUR"]
    
    optimizer = BusRouteOptimizer()
    solution = optimizer.solve_vrp(dummy_time_matrix, dummy_demands, dummy_stops)
    
    print("Framework test completed!")
    print(json.dumps(solution, indent=2))
    return solution

if __name__ == "__main__":
    # Framework ready - waiting for Member 1's data
    print("OR-Tools VRP Solver Framework Ready!")
    print("Waiting for data from Member 1...")
    print("- Time matrix from Member 2")
    print("- Student demands and stop names from Member 1")
    
    # Test with dummy data
    test_framework()
