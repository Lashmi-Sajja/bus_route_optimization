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
        """Generates a valid initial solution where buses start at random stops."""
        print("Generating initial solution with random start points...")
        buses = self.network_data['buses']
        destination_node = self.network_data['destination_node_id']
        stops_to_visit = [node['node_id'] for node in self.nodes.values() if node['node_id'] != destination_node]
        random.shuffle(stops_to_visit)

        routes = []
        for bus in buses:
            if not stops_to_visit: break
            
            start_stop = stops_to_visit.pop()
            route = Route(bus_id=bus['bus_id'], capacity=bus['capacity'])
            route.stops = [start_stop] # Start at a random, unvisited stop
            current_load = self.nodes[start_stop]['student_demand']

            while True:
                if not stops_to_visit: break
                last_stop_on_route = route.stops[-1]
                closest_stop = None
                min_dist = float('inf')

                for stop_id in stops_to_visit:
                    dist = self.time_matrix[last_stop_on_route][stop_id]
                    if dist != -1 and dist < min_dist:
                        demand = self.nodes[stop_id]['student_demand']
                        if current_load + demand <= route.capacity:
                            min_dist = dist
                            closest_stop = stop_id
                
                if closest_stop is not None:
                    route.stops.append(closest_stop)
                    current_load += self.nodes[closest_stop]['student_demand']
                    stops_to_visit.remove(closest_stop)
                else:
                    break # No valid stop can be added
            
            route.stops.append(destination_node) # End at the college campus
            routes.append(route)

        # Assign any remaining stops
        if stops_to_visit:
            for stop_id in stops_to_visit:
                routes.sort(key=lambda r: len(r.stops))
                routes[0].stops.insert(-1, stop_id)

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
        """Calculates the total cost of a solution, assuming routes end at the destination."""
        total_cost = 0.0
        destination_node = self.network_data['destination_node_id']

        for route in solution.routes:
            route_time = 0
            route_load = 0
            current_time = 0

            # Calculate cost for the sequence of stops
            for i in range(len(route.stops) - 1):
                from_node_id = route.stops[i]
                to_node_id = route.stops[i+1]
                
                travel_time = self.time_matrix[from_node_id][to_node_id]
                if travel_time == -1:
                    route_time += 10000
                else:
                    route_time += travel_time
                
                current_time += travel_time

                node = self.nodes[to_node_id]
                route_load += node['student_demand']

                # Time Window Penalty
                earliest = node.get('earliest_arrival', 0)
                latest = node.get('latest_arrival', float('inf'))
                if current_time < earliest:
                    total_cost += (earliest - current_time) * 500
                elif current_time > latest:
                    total_cost += (current_time - latest) * 1500

            # Add cost to return to the final destination from the last stop
            last_stop = route.stops[-1]
            if last_stop != destination_node:
                return_time = self.time_matrix[last_stop][destination_node]
                if return_time == -1:
                    route_time += 10000
                else:
                    route_time += return_time

            route.travel_time = route_time
            route.load = route_load
            total_cost += route_time

            # Capacity Penalty
            if route_load > route.capacity:
                total_cost += (route_load - route.capacity) * 1000

        return total_cost
