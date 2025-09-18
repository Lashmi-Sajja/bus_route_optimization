"""
VRP Solver Core Implementation
Person 1: VRP Solver Core Developer

Main CVRP implementation using Google OR-Tools
"""

import json
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp


class VRPSolver:
    def __init__(self, data_file_path):
        """Initialize VRP solver with data from final_model_data.json"""
        self.data = self._load_data(data_file_path)
        self.time_matrix = self.data['time_matrix']
        self.stops = self.data['stops']
        self.fleet = self.data['fleet']
        self.demands = self._extract_demands()
        
    def _load_data(self, file_path):
        """Load data from JSON file"""
        with open(file_path, 'r') as f:
            return json.load(f)
    
    def _extract_demands(self):
        """Extract student demands for each stop from route data"""
        demands = [0] * len(self.stops)
        
        # Try to extract demands from existing routes
        if 'routes' in self.data:
            for route_key, route_data in self.data['routes'].items():
                if 'stops' in route_data and isinstance(route_data['stops'], dict):
                    for stop, demand in route_data['stops'].items():
                        if stop in self.data['stop_to_index']:
                            stop_idx = self.data['stop_to_index'][stop]
                            demands[stop_idx] += demand
        
        # If no demand data found, generate realistic demands
        total_demand = sum(demands)
        if total_demand == 0:
            demands = self._generate_realistic_demands()
        
        # Set depot (COLLEGE CAMPUS) demand to 0
        depot_idx = self.data['stop_to_index']['COLLEGE CAMPUS']
        demands[depot_idx] = 0
        
        return demands
    
    def _generate_realistic_demands(self):
        """Generate realistic student demand data for each stop"""
        import random
        random.seed(42)  # For reproducible results
        
        demands = [0] * len(self.stops)
        depot_idx = self.data['stop_to_index']['COLLEGE CAMPUS']
        
        # Generate demands for all stops except depot
        for i in range(len(self.stops)):
            if i != depot_idx:
                # Generate demand between 5-25 students per stop
                demands[i] = random.randint(5, 25)
        
        return demands
    
    def create_data_model(self):
        """Create data model for OR-Tools solver"""
        data = {}
        data['time_matrix'] = self.time_matrix
        data['demands'] = self.demands
        data['vehicle_capacities'] = [bus['capacity'] for bus in self.fleet['buses']]
        data['num_vehicles'] = self.fleet['total_buses']
        data['depot'] = self.data['stop_to_index']['COLLEGE CAMPUS']
        return data
    
    def time_callback(self, from_index, to_index):
        """Returns the travel time between two nodes"""
        from_node = self.manager.IndexToNode(from_index)
        to_node = self.manager.IndexToNode(to_index)
        return self.data_model['time_matrix'][from_node][to_node]
    
    def demand_callback(self, from_index):
        """Returns the demand of the node"""
        from_node = self.manager.IndexToNode(from_index)
        return self.data_model['demands'][from_node]
    
    def solve(self):
        """Solve the CVRP problem"""
        self.data_model = self.create_data_model()
        
        # Create routing index manager
        self.manager = pywrapcp.RoutingIndexManager(
            len(self.data_model['time_matrix']),
            self.data_model['num_vehicles'],
            self.data_model['depot']
        )
        
        # Create routing model
        routing = pywrapcp.RoutingModel(self.manager)
        
        # Create and register time callback
        transit_callback_index = routing.RegisterTransitCallback(self.time_callback)
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Add capacity constraint
        demand_callback_index = routing.RegisterUnaryTransitCallback(self.demand_callback)
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            self.data_model['vehicle_capacities'],  # vehicle maximum capacities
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
        
        # Solve the problem
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            return self._extract_solution(routing, solution)
        else:
            return None
    
    def _extract_solution(self, routing, solution):
        """Extract solution from OR-Tools solver"""
        routes = []
        total_time = 0
        total_students = 0
        
        for vehicle_id in range(self.data_model['num_vehicles']):
            index = routing.Start(vehicle_id)
            route_time = 0
            route_students = 0
            route_stops = []
            
            while not routing.IsEnd(index):
                node_index = self.manager.IndexToNode(index)
                route_stops.append(self.stops[node_index])
                route_students += self.data_model['demands'][node_index]
                
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
            # Add final stop (depot)
            final_node = self.manager.IndexToNode(index)
            route_stops.append(self.stops[final_node])
            
            if len(route_stops) > 2:  # Only include routes with actual stops
                routes.append({
                    'route_id': f'Route_{vehicle_id + 1}',
                    'bus_id': f'Bus_{vehicle_id + 1}',
                    'stops': route_stops,
                    'total_time': route_time,
                    'students_served': route_students,
                    'capacity_utilization': route_students / self.fleet['buses'][vehicle_id]['capacity']
                })
                
                total_time += route_time
                total_students += route_students
        
        return {
            'optimized_routes': routes,
            'summary': {
                'total_buses_used': len(routes),
                'total_time': total_time,
                'total_students': total_students,
                'average_route_time': total_time / len(routes) if routes else 0
            }
        }


def main():
    """Main function to run VRP solver"""
    solver = VRPSolver('../OR_Tools/final_model_data.json')
    solution = solver.solve()
    
    if solution:
        print("✅ Solution found!")
        print(f"Total buses used: {solution['summary']['total_buses_used']}")
        print(f"Total students served: {solution['summary']['total_students']}")
        print(f"Average route time: {solution['summary']['average_route_time']:.1f} minutes")
        
        for route in solution['optimized_routes']:
            print(f"\n{route['route_id']}: {route['students_served']} students, "
                  f"{route['total_time']} min, {route['capacity_utilization']:.2f} utilization")
    else:
        print("❌ No solution found")


if __name__ == "__main__":
    main()
