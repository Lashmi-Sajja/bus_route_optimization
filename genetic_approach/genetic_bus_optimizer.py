import random
import numpy as np
import pandas as pd
from typing import List, Dict, Tuple
from pathlib import Path
import sys
sys.path.append('happy_ride/src')
from data_processor import DataProcessor

class GeneticBusOptimizer:
    def __init__(self, data_processor: DataProcessor, population_size: int = 30, 
                 mutation_rate: float = 0.1, generations: int = 50):
        self.data_processor = data_processor
        self.population_size = population_size
        self.mutation_rate = mutation_rate
        self.generations = generations
        
        # Load data
        self.students_df = data_processor.load_student_data()
        self.fleet_config = data_processor.load_fleet_config()
        self.existing_routes = data_processor.load_existing_routes()
        
        # Process data
        self.stops = self._get_unique_stops()
        self.stop_students = self._map_students_to_stops()
        self.distance_matrix = self._create_distance_matrix()
        self.buses = [(bus['route'], bus['seat_capacity']) for bus in self.fleet_config['buses']]
        
    def _get_unique_stops(self) -> List[str]:
        """Get all unique pickup locations"""
        return list(self.students_df['pickup_location'].unique())
    
    def _map_students_to_stops(self) -> Dict[str, int]:
        """Count students at each stop"""
        return self.students_df['pickup_location'].value_counts().to_dict()
    
    def _create_distance_matrix(self) -> np.ndarray:
        """Create distance matrix with geographical clustering"""
        n = len(self.stops)
        distances = np.zeros((n, n))
        
        # Create clusters based on area names
        clusters = self._cluster_stops_by_area()
        
        for i in range(n):
            for j in range(n):
                if i != j:
                    stop1_cluster = clusters.get(self.stops[i], 0)
                    stop2_cluster = clusters.get(self.stops[j], 0)
                    
                    if stop1_cluster == stop2_cluster:
                        # Same cluster - shorter distance
                        distances[i][j] = np.random.uniform(2, 8)
                    else:
                        # Different clusters - longer distance
                        distances[i][j] = np.random.uniform(15, 35)
        
        return distances
    
    def _cluster_stops_by_area(self) -> Dict[str, int]:
        """Cluster stops by geographical area keywords"""
        area_keywords = {
            0: ['MIYAPUR', 'KONDAPUR', 'HAFEEZPET', 'LINGAMPALLY', 'KPHB'],
            1: ['KOMPALLY', 'BOLLARAM', 'JEEDIMETLA', 'SURARAM', 'CHINTAL'],
            2: ['GACHIBOWLI', 'MADINAGUDA', 'CHIREC', 'BEERAMGUDA'],
            3: ['SECUNDERABAD', 'MOULALI', 'AS RAO NAGAR', 'TIRUMALGIRI'],
            4: ['JUBLI HILLS', 'TOLICHOWKI', 'MEHADIPATNAM', 'ERRAGADDA'],
            5: ['L.B.NAGAR', 'MOOSAPET', 'GANGARAM', 'KALYAN NAGAR']
        }
        
        clusters = {}
        for stop in self.stops:
            stop_upper = stop.upper()
            assigned = False
            
            for cluster_id, keywords in area_keywords.items():
                if any(keyword in stop_upper for keyword in keywords):
                    clusters[stop] = cluster_id
                    assigned = True
                    break
            
            if not assigned:
                clusters[stop] = len(area_keywords)  # Default cluster
        
        return clusters
    
    def _create_individual(self) -> List[List[int]]:
        """Create route assignment with geographical clustering"""
        clusters = self._cluster_stops_by_area()
        
        # Group stops by cluster
        clustered_stops = {}
        for i, stop in enumerate(self.stops):
            cluster_id = clusters.get(stop, 0)
            if cluster_id not in clustered_stops:
                clustered_stops[cluster_id] = []
            clustered_stops[cluster_id].append(i)
        
        # Shuffle within each cluster
        for cluster_stops in clustered_stops.values():
            random.shuffle(cluster_stops)
        
        routes = []
        cluster_keys = list(clustered_stops.keys())
        random.shuffle(cluster_keys)
        
        current_cluster_idx = 0
        current_stop_idx = 0
        
        for bus_id, capacity in self.buses:
            route_stops = []
            current_load = 0
            
            while current_load < capacity and current_cluster_idx < len(cluster_keys):
                cluster_id = cluster_keys[current_cluster_idx]
                cluster_stops = clustered_stops[cluster_id]
                
                if current_stop_idx >= len(cluster_stops):
                    current_cluster_idx += 1
                    current_stop_idx = 0
                    continue
                
                stop_idx = cluster_stops[current_stop_idx]
                stop_name = self.stops[stop_idx]
                students_at_stop = self.stop_students.get(stop_name, 0)
                
                if current_load + students_at_stop <= capacity:
                    route_stops.append(stop_idx)
                    current_load += students_at_stop
                    current_stop_idx += 1
                else:
                    current_cluster_idx += 1
                    current_stop_idx = 0
            
            routes.append(route_stops)
        
        return routes
    
    def _fitness(self, individual: List[List[int]]) -> float:
        """Calculate fitness based on total distance and capacity utilization"""
        total_distance = 0
        total_utilization = 0
        
        for route_idx, route in enumerate(individual):
            if not route:
                continue
                
            # Calculate route distance
            route_distance = 0
            for i in range(len(route)):
                from_stop = route[i]
                to_stop = route[(i + 1) % len(route)]
                route_distance += self.distance_matrix[from_stop][to_stop]
            
            total_distance += route_distance
            
            # Calculate capacity utilization
            bus_capacity = self.buses[route_idx][1]
            route_load = sum(self.stop_students.get(self.stops[stop_idx], 0) for stop_idx in route)
            utilization = route_load / bus_capacity if bus_capacity > 0 else 0
            total_utilization += utilization
        
        # Fitness favors shorter distances and higher utilization
        return 1000 / (1 + total_distance) + total_utilization * 10
    
    def _crossover(self, parent1: List[List[int]], parent2: List[List[int]]) -> List[List[int]]:
        """Crossover between two route assignments"""
        child = []
        used_stops = set()
        
        for i in range(len(self.buses)):
            if random.random() < 0.5:
                route = [stop for stop in parent1[i] if stop not in used_stops]
            else:
                route = [stop for stop in parent2[i] if stop not in used_stops]
            
            child.append(route)
            used_stops.update(route)
        
        # Assign remaining stops
        all_stops = set(range(len(self.stops)))
        remaining_stops = list(all_stops - used_stops)
        random.shuffle(remaining_stops)
        
        for stop in remaining_stops:
            # Find bus with available capacity
            for i, (bus_id, capacity) in enumerate(self.buses):
                current_load = sum(self.stop_students.get(self.stops[s], 0) for s in child[i])
                stop_load = self.stop_students.get(self.stops[stop], 0)
                
                if current_load + stop_load <= capacity:
                    child[i].append(stop)
                    break
        
        return child
    
    def _mutate(self, individual: List[List[int]]) -> List[List[int]]:
        """Mutate by swapping stops between routes"""
        if random.random() < self.mutation_rate:
            # Find two non-empty routes
            non_empty_routes = [i for i, route in enumerate(individual) if route]
            if len(non_empty_routes) >= 2:
                route1_idx, route2_idx = random.sample(non_empty_routes, 2)
                
                if individual[route1_idx] and individual[route2_idx]:
                    # Swap random stops
                    stop1 = random.choice(individual[route1_idx])
                    stop2 = random.choice(individual[route2_idx])
                    
                    # Check capacity constraints
                    route1_load = sum(self.stop_students.get(self.stops[s], 0) for s in individual[route1_idx])
                    route2_load = sum(self.stop_students.get(self.stops[s], 0) for s in individual[route2_idx])
                    
                    stop1_students = self.stop_students.get(self.stops[stop1], 0)
                    stop2_students = self.stop_students.get(self.stops[stop2], 0)
                    
                    cap1 = self.buses[route1_idx][1]
                    cap2 = self.buses[route2_idx][1]
                    
                    if (route1_load - stop1_students + stop2_students <= cap1 and 
                        route2_load - stop2_students + stop1_students <= cap2):
                        
                        individual[route1_idx].remove(stop1)
                        individual[route2_idx].remove(stop2)
                        individual[route1_idx].append(stop2)
                        individual[route2_idx].append(stop1)
        
        return individual
    
    def optimize(self) -> Tuple[List[List[int]], float]:
        """Run genetic algorithm optimization"""
        population = [self._create_individual() for _ in range(self.population_size)]
        
        for generation in range(self.generations):
            fitness_scores = [self._fitness(individual) for individual in population]
            
            # Create new population
            new_population = []
            for _ in range(self.population_size):
                parent1 = self._tournament_select(population, fitness_scores)
                parent2 = self._tournament_select(population, fitness_scores)
                child = self._crossover(parent1, parent2)
                child = self._mutate(child)
                new_population.append(child)
            
            population = new_population
            
            if generation % 10 == 0:
                best_fitness = max(fitness_scores)
                print(f"Generation {generation}: Best fitness = {best_fitness:.2f}")
        
        # Return best solution
        final_fitness = [self._fitness(individual) for individual in population]
        best_idx = np.argmax(final_fitness)
        return population[best_idx], final_fitness[best_idx]
    
    def _tournament_select(self, population: List[List[List[int]]], fitness_scores: List[float]) -> List[List[int]]:
        """Tournament selection"""
        tournament_size = 3
        tournament_indices = random.sample(range(len(population)), tournament_size)
        tournament_fitness = [fitness_scores[i] for i in tournament_indices]
        winner_idx = tournament_indices[np.argmax(tournament_fitness)]
        return population[winner_idx]
    
    def format_results(self, best_solution: List[List[int]]) -> Dict:
        """Format results for output"""
        results = {
            'routes': {},
            'summary': {
                'total_students': len(self.students_df),
                'total_stops': len(self.stops),
                'buses_used': 0
            }
        }
        
        total_assigned = 0
        for i, route in enumerate(best_solution):
            if route:
                bus_id, capacity = self.buses[i]
                route_stops = [self.stops[stop_idx] for stop_idx in route]
                students_count = sum(self.stop_students.get(stop, 0) for stop in route_stops)
                
                results['routes'][f'Bus_{bus_id}'] = {
                    'stops': route_stops,
                    'students_count': students_count,
                    'capacity': capacity,
                    'utilization': f"{(students_count/capacity)*100:.1f}%"
                }
                
                total_assigned += students_count
                results['summary']['buses_used'] += 1
        
        results['summary']['students_assigned'] = total_assigned
        return results

if __name__ == "__main__":
    # Initialize and run optimization
    data_processor = DataProcessor("happy_ride/data")
    optimizer = GeneticBusOptimizer(data_processor)
    
    print("Starting genetic algorithm optimization...")
    best_solution, fitness = optimizer.optimize()
    
    print(f"\nOptimization complete! Final fitness: {fitness:.2f}")
    
    # Format and display results
    results = optimizer.format_results(best_solution)
    
    print(f"\n=== OPTIMIZATION RESULTS ===")
    print(f"Total students: {results['summary']['total_students']}")
    print(f"Students assigned: {results['summary']['students_assigned']}")
    print(f"Buses used: {results['summary']['buses_used']}")
    
    print(f"\n=== ROUTE DETAILS ===")
    for bus_id, route_info in results['routes'].items():
        print(f"\n{bus_id}:")
        print(f"  Capacity: {route_info['capacity']} (Utilization: {route_info['utilization']})")
        print(f"  Students: {route_info['students_count']}")
        print(f"  Stops: {', '.join(route_info['stops'][:3])}{'...' if len(route_info['stops']) > 3 else ''}")
