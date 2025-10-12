"""VRP Solver using Google OR-Tools"""
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

class VRPSolver:
    def __init__(self, data):
        self.data = data
        self.manager = None
        self.routing = None
        
    def solve(self):
        """Solve the VRP problem"""
        # Create routing index manager
        self.manager = pywrapcp.RoutingIndexManager(
            len(self.data['time_matrix']),
            self.data['num_vehicles'],
            self.data['depot']
        )
        
        # Create routing model
        self.routing = pywrapcp.RoutingModel(self.manager)
        
        # Add time constraint
        def time_callback(from_index, to_index):
            from_node = self.manager.IndexToNode(from_index)
            to_node = self.manager.IndexToNode(to_index)
            return int(self.data['time_matrix'][from_node][to_node])
        
        time_callback_index = self.routing.RegisterTransitCallback(time_callback)
        self.routing.SetArcCostEvaluatorOfAllVehicles(time_callback_index)
        
        # Add capacity constraint
        def demand_callback(from_index):
            from_node = self.manager.IndexToNode(from_index)
            return self.data['demands'][from_node]
        
        demand_callback_index = self.routing.RegisterUnaryTransitCallback(demand_callback)
        self.routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            [self.data['vehicle_capacity']] * self.data['num_vehicles'],
            True,  # start cumul to zero
            'Capacity'
        )
        
        # Set maximum vehicles (will use as many as needed)
        self.routing.SetMaximumNumberOfActiveVehicles(self.data['num_vehicles'])
        
        # Set search parameters
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.time_limit.seconds = 30
        
        # Solve
        solution = self.routing.SolveWithParameters(search_parameters)
        
        if solution:
            return self._extract_solution(solution)
        return None
    
    def _extract_solution(self, solution):
        """Extract routes from solution"""
        routes = []
        total_time = 0
        
        for vehicle_id in range(self.data['num_vehicles']):
            index = self.routing.Start(vehicle_id)
            route_stops = []
            route_time = 0
            route_load = 0
            
            while not self.routing.IsEnd(index):
                node_index = self.manager.IndexToNode(index)
                stop_name = self.data['stops'][node_index]
                students = self.data['demands'][node_index]
                
                route_stops.append({
                    'stop': stop_name,
                    'students': students
                })
                route_load += students
                
                previous_index = index
                index = solution.Value(self.routing.NextVar(index))
                route_time += self.routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
            # Add final depot
            final_node = self.manager.IndexToNode(index)
            route_stops.append({
                'stop': self.data['stops'][final_node],
                'students': 0
            })
            
            if len(route_stops) > 2:  # More than just depot start/end
                routes.append({
                    'bus_id': f'Bus_{vehicle_id + 1}',
                    'stops': route_stops,
                    'total_time_minutes': route_time,
                    'students_served': route_load,
                    'capacity_utilization': route_load / self.data['vehicle_capacity']
                })
                total_time += route_time
        
        return {
            'routes': routes,
            'summary': {
                'total_buses_used': len(routes),
                'total_time_minutes': total_time,
                'total_students_served': sum(r['students_served'] for r in routes),
                'average_capacity_utilization': sum(r['capacity_utilization'] for r in routes) / len(routes) if routes else 0
            }
        }
