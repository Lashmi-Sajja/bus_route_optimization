"""
Vehicle Routing Problem solver using Google OR-Tools for bus route optimization.
"""

from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class BusRouteOptimizer:
    """Optimizes bus routes using Vehicle Routing Problem (VRP) solver."""
    
    def __init__(self, problem_data: Dict):
        """
        Initialize the optimizer with problem data.
        
        Args:
            problem_data: Dictionary containing buses, stops, matrices, etc.
        """
        self.problem_data = problem_data
        self.buses = problem_data['buses']
        self.stops = problem_data['stops']
        self.time_matrix = problem_data['time_matrix']
        self.distance_matrix = problem_data['distance_matrix']
        
        # Create data model for OR-Tools
        self.data = self._create_data_model()
        
    def _create_data_model(self) -> Dict:
        """Create data model for OR-Tools VRP solver."""
        
        # Include depot (starting point) in the matrix
        # Assume depot is at index 0, stops start from index 1
        num_locations = len(self.stops) + 1  # +1 for depot
        
        # Extend time matrix to include depot
        extended_time_matrix = np.zeros((num_locations, num_locations))
        
        # Set depot to first stop times (assuming depot is close to first stop)
        depot_times = np.mean(self.time_matrix, axis=1)  # Average time from depot to each stop
        
        # Fill the extended matrix
        extended_time_matrix[0, 1:] = depot_times  # Depot to stops
        extended_time_matrix[1:, 0] = depot_times  # Stops to depot
        extended_time_matrix[1:, 1:] = self.time_matrix  # Stop to stop
        
        # Convert to integer (OR-Tools requirement)
        time_matrix_int = (extended_time_matrix * 10).astype(int)  # Scale up for precision
        
        data = {
            'time_matrix': time_matrix_int.tolist(),
            'num_vehicles': len(self.buses),
            'depot': 0,  # Depot is at index 0
            'demands': [0] + [stop['student_count'] for stop in self.stops],  # 0 demand for depot
            'vehicle_capacities': [bus['capacity'] for bus in self.buses],
            'time_windows': self._get_time_windows(),
            'service_times': [0] + [stop.get('service_time', 2) * 10 for stop in self.stops]  # Scale service times
        }
        
        return data
    
    def _get_time_windows(self) -> List[Tuple[int, int]]:
        """Convert time windows to minutes from start of day."""
        time_windows = [(0, 1440)]  # Depot: 0-24 hours in minutes
        
        for stop in self.stops:
            early_time = self._time_to_minutes(stop.get('early_time', '07:30'))
            late_time = self._time_to_minutes(stop.get('late_time', '08:30'))
            time_windows.append((early_time * 10, late_time * 10))  # Scale for consistency
        
        return time_windows
    
    def _time_to_minutes(self, time_str: str) -> int:
        """Convert time string 'HH:MM' to minutes from midnight."""
        hours, minutes = map(int, time_str.split(':'))
        return hours * 60 + minutes
    
    def solve(self) -> Optional[Dict]:
        """
        Solve the bus routing problem.
        
        Returns:
            Solution dictionary or None if no solution found
        """
        
        # Create the routing index manager
        manager = pywrapcp.RoutingIndexManager(
            len(self.data['time_matrix']),
            self.data['num_vehicles'],
            self.data['depot']
        )
        
        # Create routing model
        routing = pywrapcp.RoutingModel(manager)
        
        # Create and register transit callback
        def time_callback(from_index, to_index):
            """Return travel time between two points."""
            from_node = manager.IndexToNode(from_index)
            to_node = manager.IndexToNode(to_index)
            return self.data['time_matrix'][from_node][to_node] + self.data['service_times'][from_node]
        
        transit_callback_index = routing.RegisterTransitCallback(time_callback)
        
        # Define cost of each arc
        routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
        
        # Add capacity constraint
        def demand_callback(from_index):
            """Return demand of the node."""
            from_node = manager.IndexToNode(from_index)
            return self.data['demands'][from_node]
        
        demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
        
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            self.data['vehicle_capacities'],  # vehicle maximum capacities
            True,  # start cumul to zero
            'Capacity'
        )
        
        # Add time window constraints
        routing.AddDimension(
            transit_callback_index,
            300,  # allow waiting time (5 hours in scaled units)
            3000,  # maximum time per vehicle (50 hours in scaled units)
            False,  # don't force start cumul to zero
            'Time'
        )
        time_dimension = routing.GetDimensionOrDie('Time')
        
        # Add time window constraints for each location except depot
        for location_idx, time_window in enumerate(self.data['time_windows']):
            if location_idx == 0:
                continue
            index = manager.NodeToIndex(location_idx)
            time_dimension.CumulVar(index).SetRange(time_window[0], time_window[1])
        
        # Add time window constraints for vehicles' starts and ends
        for vehicle_id in range(self.data['num_vehicles']):
            start_index = routing.Start(vehicle_id)
            end_index = routing.End(vehicle_id)
            time_dimension.SetCumulVarSoftUpperBound(end_index, 1000, 100000)  # Soft constraint for end time
        
        # Instantiate route start and end times to produce feasible times
        for i in range(self.data['num_vehicles']):
            routing.AddVariableMinimizedByFinalizer(
                time_dimension.CumulVar(routing.Start(i))
            )
            routing.AddVariableMinimizedByFinalizer(
                time_dimension.CumulVar(routing.End(i))
            )
        
        # Setting first solution heuristic
        search_parameters = pywrapcp.DefaultRoutingSearchParameters()
        search_parameters.first_solution_strategy = (
            routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
        )
        search_parameters.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        search_parameters.time_limit.seconds = 30
        search_parameters.log_search = True
        
        # Solve the problem
        logger.info("Starting route optimization...")
        solution = routing.SolveWithParameters(search_parameters)
        
        if solution:
            logger.info(f"Solution found! Objective value: {solution.ObjectiveValue()}")
            return self._extract_solution(manager, routing, solution)
        else:
            logger.error("No solution found!")
            return None
    
    def _extract_solution(self, manager, routing, solution) -> Dict:
        """Extract and format the solution."""
        
        routes = []
        total_time = 0
        total_students = 0
        
        for vehicle_id in range(self.data['num_vehicles']):
            route = []
            route_time = 0
            route_students = 0
            
            index = routing.Start(vehicle_id)
            
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                
                if node_index > 0:  # Skip depot
                    stop_info = {
                        'stop_id': self.stops[node_index - 1]['stop_id'],
                        'stop_name': self.stops[node_index - 1]['stop_name'],
                        'students': self.stops[node_index - 1]['student_count'],
                        'arrival_time': solution.Value(routing.GetDimensionOrDie('Time').CumulVar(index)) / 10,
                        'latitude': self.stops[node_index - 1]['latitude'],
                        'longitude': self.stops[node_index - 1]['longitude']
                    }
                    route.append(stop_info)
                    route_students += stop_info['students']
                
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                
                if not routing.IsEnd(index):
                    route_time += self.data['time_matrix'][manager.IndexToNode(previous_index)][manager.IndexToNode(index)]
            
            if route:  # Only add non-empty routes
                route_info = {
                    'bus_id': self.buses[vehicle_id]['bus_id'],
                    'capacity': self.buses[vehicle_id]['capacity'],
                    'stops': route,
                    'total_students': route_students,
                    'total_time': route_time / 10,  # Convert back from scaled time
                    'utilization': route_students / self.buses[vehicle_id]['capacity']
                }
                routes.append(route_info)
                total_time += route_time
                total_students += route_students
        
        # Calculate metrics
        total_capacity = sum(bus['capacity'] for bus in self.buses)
        avg_utilization = total_students / total_capacity if total_capacity > 0 else 0
        
        solution_data = {
            'routes': routes,
            'summary': {
                'total_buses_used': len([r for r in routes if r['stops']]),
                'total_students': total_students,
                'total_travel_time': total_time / 10,
                'average_utilization': avg_utilization,
                'objective_value': solution.ObjectiveValue(),
                'routes_count': len(routes)
            }
        }
        
        return solution_data
    
    def print_solution(self, solution: Dict):
        """Print solution in a readable format."""
        if not solution:
            print("No solution to display")
            return
        
        print("\n" + "="*80)
        print("BUS ROUTE OPTIMIZATION SOLUTION")
        print("="*80)
        
        print(f"\nSUMMARY:")
        print(f"Total buses used: {solution['summary']['total_buses_used']}")
        print(f"Total students: {solution['summary']['total_students']}")
        print(f"Total travel time: {solution['summary']['total_travel_time']:.2f} minutes")
        print(f"Average utilization: {solution['summary']['average_utilization']:.2%}")
        
        print(f"\nROUTE DETAILS:")
        for i, route in enumerate(solution['routes']):
            if not route['stops']:
                continue
                
            print(f"\n--- Route {i+1}: {route['bus_id']} ---")
            print(f"Capacity: {route['capacity']}, Students: {route['total_students']}, "
                  f"Utilization: {route['utilization']:.2%}")
            print(f"Total time: {route['total_time']:.2f} minutes")
            
            print("Stops sequence:")
            for j, stop in enumerate(route['stops']):
                print(f"  {j+1}. {stop['stop_name']} ({stop['stop_id']}) - "
                      f"{stop['students']} students - Arrival: {stop['arrival_time']:.1f} min")


def main():
    """Test the VRP solver."""
    from ..data_loader import DataLoader
    
    # Load data
    loader = DataLoader()
    loader.load_buses_data()
    loader.load_stops_data()
    loader.load_time_matrix()
    
    problem_data = loader.get_problem_data()
    
    # Solve optimization problem
    optimizer = BusRouteOptimizer(problem_data)
    solution = optimizer.solve()
    
    if solution:
        optimizer.print_solution(solution)
    else:
        print("Failed to find a solution")


if __name__ == "__main__":
    main()