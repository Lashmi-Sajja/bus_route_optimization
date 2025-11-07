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
        # Check config first to decide which demand scenario to use
        try:
            from config.constraint_config import USE_HIGH_DEMAND, USE_TARGET_DEMAND
            if USE_HIGH_DEMAND:
                print("INFO: High-demand scenario enabled (588 students).")
                demands = self._generate_high_demand()
            elif USE_TARGET_DEMAND:
                print("INFO: Target-demand scenario enabled (466 students).")
                demands = self._generate_target_demand(target_total_students=466)
            else:
                print("INFO: Normal-demand scenario enabled (random).")
                demands = self._generate_normal_demand()
        except ImportError:
            print("WARN: Demand config not found. Using normal-demand scenario.")
            demands = self._generate_normal_demand()

        # Set depot (COLLEGE CAMPUS) demand to 0
        depot_idx = self.data['stop_to_index']['COLLEGE CAMPUS']
        demands[depot_idx] = 0

        return demands

    def _generate_target_demand(self, target_total_students):
        """Generate demands that sum up to a target total, distributing randomly."""
        import random
        random.seed(42) # Ensure reproducibility

        num_stops = len(self.stops)
        depot_idx = self.data['stop_to_index']['COLLEGE CAMPUS']
        
        # Initialize demands with a base value to ensure all stops have some demand
        # and to make it easier to reach the target total.
        base_demand_per_stop = 5
        demands = [base_demand_per_stop] * num_stops
        demands[depot_idx] = 0 # Depot has no demand

        current_total_students = sum(demands)
        remaining_students = target_total_students - current_total_students

        # Distribute remaining students randomly among non-depot stops
        non_depot_stops_indices = [i for i in range(num_stops) if i != depot_idx]
        
        while remaining_students > 0 and non_depot_stops_indices:
            # Pick a random non-depot stop
            stop_index = random.choice(non_depot_stops_indices)
            
            # Add a random amount of demand (e.g., 1 to 5)
            # Ensure demand doesn't exceed a reasonable max (e.g., 25)
            add_demand = random.randint(1, min(remaining_students, 25 - demands[stop_index]))
            
            if add_demand > 0:
                demands[stop_index] += add_demand
                remaining_students -= add_demand
            
            # If a stop reaches max demand, remove it from consideration
            if demands[stop_index] >= 25:
                non_depot_stops_indices.remove(stop_index)
        
        # Final check and adjustment if total is slightly off
        final_total = sum(demands)
        if final_total != target_total_students:
            print(f"WARN: Target demand not exactly met. Final total: {final_total}, Target: {target_total_students}")
            # Simple adjustment: add/remove from a random non-depot stop
            diff = target_total_students - final_total
            if diff != 0:
                # Ensure we don't pick the depot or a stop that would go negative
                eligible_stops = [i for i in range(num_stops) if i != depot_idx and (demands[i] + diff >= 0)]
                if eligible_stops:
                    stop_index = random.choice(eligible_stops)
                    demands[stop_index] += diff
                    print(f"Adjusted demand at stop {self.stops[stop_index]} by {diff}. New total: {sum(demands)}")
                else:
                    print("WARN: Could not make final demand adjustment without going negative or affecting depot.")

        return demands
    
    def _generate_realistic_demands(self):
        """Generate realistic student demand data for each stop"""
        try:
            from config.constraint_config import FORCE_ALL_BUSES
            if FORCE_ALL_BUSES:
                return self._generate_high_demand()
        except ImportError:
            pass
        
        return self._generate_normal_demand()
    
    def _generate_high_demand(self):
        """Generate high demand to force all 15 buses usage"""
        from data.enhanced_demand_generator import generate_high_demand_scenario
        return generate_high_demand_scenario("OR_Tools/final_model_data.json")
    
    def _generate_normal_demand(self):
        """Generate normal demand (original implementation)"""
        import random
        random.seed(42)
        
        demands = [0] * len(self.stops)
        depot_idx = self.data['stop_to_index']['COLLEGE CAMPUS']

        for i in range(len(self.stops)):
            if i != depot_idx:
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
        # If the destination is the depot, return 0 cost to model one-way trips
        if to_node == self.data_model['depot']:
            return 0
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

        # Add time constraint to limit maximum route duration (TEMPORARILY DISABLED FOR DIAGNOSTIC)
        # routing.AddDimension(
        #     transit_callback_index,
        #     0,  # no slack
        #     220,  # maximum time per route (minutes)
        #     True,  # start cumul to zero
        #     'Time'
        # )

        
        # Add capacity constraint
        demand_callback_index = routing.RegisterUnaryTransitCallback(self.demand_callback)
        routing.AddDimensionWithVehicleCapacity(
            demand_callback_index,
            0,  # null capacity slack
            self.data_model['vehicle_capacities'],  # vehicle maximum capacities
            True,  # start cumul to zero
            'Capacity'
        )
        
        # Force all buses to be used if configured
        try:
            from config.constraint_config import FORCE_ALL_BUSES, TOTAL_BUSES
            if FORCE_ALL_BUSES:
                # Force minimum vehicles by setting vehicle fixed cost
                for vehicle_id in range(TOTAL_BUSES):
                    routing.SetFixedCostOfVehicle(1000, vehicle_id)
        except ImportError:
            pass
        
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
            
            # The last stop is the depot, which we ignore for one-way routes
            # final_node = self.manager.IndexToNode(index)
            # route_stops.append(self.stops[final_node])
            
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
    solver = VRPSolver('../../OR_Tools/final_model_data.json')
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
