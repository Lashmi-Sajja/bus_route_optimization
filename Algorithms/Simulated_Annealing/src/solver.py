import random
import math
import copy
from typing import Dict, List

from Algorithms.Simulated_Annealing.src.data_structures import Solution, Route

class SASolver:
    """Solves the CVRPTW using Simulated Annealing."""

    def __init__(self, network_data: Dict, initial_temp: float, final_temp: float, cooling_rate: float):
        self.network_data = network_data
        self.initial_temp = initial_temp
        self.final_temp = final_temp
        self.cooling_rate = cooling_rate
        self.nodes = {node['node_id']: node for node in network_data['nodes']}
        self.time_matrix = network_data['time_matrix']

    def solve(self) -> Solution:
        """Main entry point to run the SA algorithm."""
        initial_solution = self._generate_initial_solution()
        current_solution = copy.deepcopy(initial_solution)
        best_solution = copy.deepcopy(initial_solution)

        temperature = self.initial_temp

        while temperature > self.final_temp:
            neighbor = self._generate_neighbor(current_solution)

            current_cost = self.calculate_cost(current_solution)
            neighbor_cost = self.calculate_cost(neighbor)

            delta_cost = neighbor_cost - current_cost

            if delta_cost < 0 or random.uniform(0, 1) < math.exp(-delta_cost / temperature):
                current_solution = copy.deepcopy(neighbor)

            if self.calculate_cost(current_solution) < self.calculate_cost(best_solution):
                best_solution = copy.deepcopy(current_solution)
            
            temperature *= self.cooling_rate

        best_solution.cost = self.calculate_cost(best_solution)
        return best_solution

    def _generate_initial_solution(self) -> Solution:
        """Generates a valid initial solution using a greedy nearest-neighbor heuristic."""
        print("Generating initial solution using greedy heuristic...")
        buses = self.network_data['buses']
        # Create a list of all stops that need to be visited (excluding the depot)
        stops_to_visit = [node['node_id'] for node in self.nodes.values() if node['node_id'] != 0]
        random.shuffle(stops_to_visit)

        routes = []
        for bus in buses:
            route = Route(bus_id=bus['bus_id'], capacity=bus['capacity'])
            route.stops = [0] # Start at depot
            current_load = 0

            while True:
                last_stop_on_route = route.stops[-1]
                closest_stop = None
                min_dist = float('inf')

                # Find the nearest, unvisited stop
                for stop_id in stops_to_visit:
                    dist = self.time_matrix[last_stop_on_route][stop_id]
                    if dist < min_dist:
                        min_dist = dist
                        closest_stop = stop_id
                
                if closest_stop is not None:
                    demand = self.nodes[closest_stop]['student_demand']
                    if current_load + demand <= route.capacity:
                        route.stops.append(closest_stop)
                        current_load += demand
                        stops_to_visit.remove(closest_stop)
                    else:
                        # Bus is full or no stop fits, break to finalize route
                        break 
                else:
                    # No more stops to visit
                    break
            
            route.stops.append(0) # Return to depot
            routes.append(route)

        # If any stops are still unvisited (e.g., due to capacity), force-assign them.
        if stops_to_visit:
            print(f"Warning: {len(stops_to_visit)} stops could not be assigned initially. Force-assigning.")
            for stop_id in stops_to_visit:
                # Add to the route with the fewest stops
                routes.sort(key=lambda r: len(r.stops))
                routes[0].stops.insert(-1, stop_id) # Insert before the last depot visit

        return Solution(routes=routes)

    def _generate_neighbor(self, solution: Solution) -> Solution:
        """Generates a neighbor solution by applying a random move."""
        neighbor = copy.deepcopy(solution)
        
        # Ensure there are routes to modify
        if not neighbor.routes:
            return neighbor

        move = random.choice(['reinsert', 'swap_intra', 'swap_inter'])

        if move == 'reinsert' and sum(len(r.stops) for r in neighbor.routes) > 4:
            # --- Reinsert a stop into a different position (or different route) ---
            # Select a random route with at least one stop (besides depot)
            route1 = random.choice([r for r in neighbor.routes if len(r.stops) > 2])
            if len(route1.stops) > 2:
                stop_idx = random.randint(1, len(route1.stops) - 2)
                stop_to_move = route1.stops.pop(stop_idx)

                # Select a random route to insert into
                route2 = random.choice(neighbor.routes)
                insert_pos = random.randint(1, len(route2.stops) - 1)
                route2.stops.insert(insert_pos, stop_to_move)

        elif move == 'swap_intra' and sum(len(r.stops) for r in neighbor.routes) > 5:
            # --- Swap two stops within the same route ---
            route = random.choice([r for r in neighbor.routes if len(r.stops) > 3])
            if len(route.stops) > 3:
                idx1, idx2 = random.sample(range(1, len(route.stops) - 1), 2)
                route.stops[idx1], route.stops[idx2] = route.stops[idx2], route.stops[idx1]

        else: # Default to inter-route swap if other moves fail or are chosen
            # --- Swap two stops between two different routes ---
            routable_routes = [r for r in neighbor.routes if len(r.stops) > 2]
            if len(routable_routes) >= 2:
                route1, route2 = random.sample(routable_routes, 2)
                
                idx1 = random.randint(1, len(route1.stops) - 2)
                idx2 = random.randint(1, len(route2.stops) - 2)

                stop1 = route1.stops[idx1]
                stop2 = route2.stops[idx2]

                route1.stops[idx1] = stop2
                route2.stops[idx2] = stop1

        return neighbor

    def calculate_cost(self, solution: Solution) -> float:
        """Calculates the total cost of a solution (time + penalties)."""
        total_cost = 0.0
        for route in solution.routes:
            route_time = 0
            route_load = 0
            for i in range(len(route.stops) - 1):
                from_node = route.stops[i]
                to_node = route.stops[i+1]
                
                time = self.time_matrix[from_node][to_node]
                if time == -1: # Invalid path
                    route_time += 10000  # Large penalty for broken path
                else:
                    route_time += time

                # Load is only added for actual stops, not the depot
                if to_node != 0:
                    route_load += self.nodes[to_node]['student_demand']
            
            route.travel_time = route_time
            route.load = route_load
            total_cost += route_time

            # Add penalty for capacity violation
            if route_load > route.capacity:
                total_cost += (route_load - route.capacity) * 1000 # Penalty weight

            # Placeholder for Time Window Penalty
            # As noted, time window data is missing from the current JSON.

        return total_cost
