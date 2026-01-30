import random
import numpy as np
import pandas as pd
from typing import List, Dict, Tuple
from pathlib import Path
import sys
sys.path.append('happy_ride/src')
from data_processor import DataProcessor

class GeneticRouteOptimizer:
    def __init__(self, data_processor: DataProcessor, population_size: int = 30, 
                 mutation_rate: float = 0.1, generations: int = 50):
        self.data_processor = data_processor
        self.population_size = population_size
        self.mutation_rate = mutation_rate
        self.generations = generations
        
        # Load existing route structure
        self.existing_routes = data_processor.load_existing_routes()
        self.students_df = data_processor.load_student_data()
        self.fleet_config = data_processor.load_fleet_config()
        
        # Create distance matrices for each route
        self.route_distances = {}
        for route_id, stops in self.existing_routes.items():
            self.route_distances[route_id] = self._create_distance_matrix(stops)
    
    def _create_distance_matrix(self, stops: List[str]) -> np.ndarray:
        """Create distance matrix for stops in a route"""
        n = len(stops)
        distances = np.zeros((n, n))
        
        for i in range(n):
            for j in range(n):
                if i != j:
                    # Simple distance based on position difference
                    distances[i][j] = abs(i - j) * np.random.uniform(2, 8)
        
        return distances
    
    def _fitness(self, route_order: List[int], route_id: int) -> float:
        """Calculate fitness for a route order"""
        if len(route_order) <= 1:
            return 1000
            
        total_distance = 0
        distance_matrix = self.route_distances[route_id]
        
        for i in range(len(route_order)):
            from_stop = route_order[i]
            to_stop = route_order[(i + 1) % len(route_order)]
            total_distance += distance_matrix[from_stop][to_stop]
        
        return 1000 / (1 + total_distance)
    
    def _create_individual(self, route_id: int) -> List[int]:
        """Create random permutation of stops for a route"""
        stops = list(range(len(self.existing_routes[route_id])))
        random.shuffle(stops)
        return stops
    
    def _crossover(self, parent1: List[int], parent2: List[int]) -> List[int]:
        """Order crossover for TSP"""
        if len(parent1) <= 2:
            return parent1.copy()
            
        start, end = sorted(random.sample(range(len(parent1)), 2))
        child = [-1] * len(parent1)
        child[start:end] = parent1[start:end]
        
        remaining = [x for x in parent2 if x not in child]
        j = 0
        for i in range(len(child)):
            if child[i] == -1:
                child[i] = remaining[j]
                j += 1
        
        return child
    
    def _mutate(self, individual: List[int]) -> List[int]:
        """Swap mutation"""
        if len(individual) > 1 and random.random() < self.mutation_rate:
            i, j = random.sample(range(len(individual)), 2)
            individual[i], individual[j] = individual[j], individual[i]
        return individual
    
    def _tournament_select(self, population: List[List[int]], fitness_scores: List[float]) -> List[int]:
        """Tournament selection"""
        tournament_size = min(3, len(population))
        tournament_indices = random.sample(range(len(population)), tournament_size)
        tournament_fitness = [fitness_scores[i] for i in tournament_indices]
        winner_idx = tournament_indices[np.argmax(tournament_fitness)]
        return population[winner_idx]
    
    def optimize_route(self, route_id: int) -> Tuple[List[int], float]:
        """Optimize single route using genetic algorithm"""
        if len(self.existing_routes[route_id]) <= 1:
            return [0], 1000
            
        population = [self._create_individual(route_id) for _ in range(self.population_size)]
        
        for generation in range(self.generations):
            fitness_scores = [self._fitness(individual, route_id) for individual in population]
            
            new_population = []
            for _ in range(self.population_size):
                parent1 = self._tournament_select(population, fitness_scores)
                parent2 = self._tournament_select(population, fitness_scores)
                child = self._crossover(parent1, parent2)
                child = self._mutate(child)
                new_population.append(child)
            
            population = new_population
        
        final_fitness = [self._fitness(individual, route_id) for individual in population]
        best_idx = np.argmax(final_fitness)
        return population[best_idx], final_fitness[best_idx]
    
    def optimize_all_routes(self) -> Dict:
        """Optimize all existing routes"""
        results = {}
        
        for route_id in self.existing_routes.keys():
            print(f"Optimizing Route {route_id}...")
            best_order, fitness = self.optimize_route(route_id)
            
            # Map back to stop names
            original_stops = self.existing_routes[route_id]
            optimized_stops = [original_stops[i] for i in best_order]
            
            # Calculate improvement
            original_order = list(range(len(original_stops)))
            original_fitness = self._fitness(original_order, route_id)
            improvement = ((fitness - original_fitness) / original_fitness) * 100
            
            results[route_id] = {
                'original_stops': original_stops,
                'optimized_stops': optimized_stops,
                'original_fitness': original_fitness,
                'optimized_fitness': fitness,
                'improvement_percent': improvement
            }
        
        return results

if __name__ == "__main__":
    data_processor = DataProcessor("happy_ride/data")
    optimizer = GeneticRouteOptimizer(data_processor)
    
    print("Optimizing existing bus routes...")
    results = optimizer.optimize_all_routes()
    
    print(f"\n=== ROUTE OPTIMIZATION RESULTS ===")
    total_improvement = 0
    improved_routes = 0
    
    for route_id, result in results.items():
        improvement = result['improvement_percent']
        if improvement > 0:
            improved_routes += 1
        total_improvement += improvement
        
        print(f"\nRoute {route_id}:")
        print(f"  Improvement: {improvement:.1f}%")
        print(f"  Original: {' -> '.join(result['original_stops'][:3])}...")
        print(f"  Optimized: {' -> '.join(result['optimized_stops'][:3])}...")
    
    avg_improvement = total_improvement / len(results)
    print(f"\n=== SUMMARY ===")
    print(f"Routes improved: {improved_routes}/{len(results)}")
    print(f"Average improvement: {avg_improvement:.1f}%")
    
    # Save detailed results to files
    output_dir = Path("optimized_routes")
    output_dir.mkdir(exist_ok=True)
    
    # Save individual route files
    for route_id, result in results.items():
        route_file = output_dir / f"Optimized_Route_{route_id}.txt"
        with open(route_file, 'w') as f:
            f.write(f"ROUTE {route_id} - OPTIMIZATION RESULTS\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Improvement: {result['improvement_percent']:.1f}%\n\n")
            
            f.write("ORIGINAL ROUTE:\n")
            for i, stop in enumerate(result['original_stops'], 1):
                f.write(f"{i:2d}. {stop}\n")
            
            f.write(f"\nORIGINAL FITNESS: {result['original_fitness']:.2f}\n\n")
            
            f.write("OPTIMIZED ROUTE:\n")
            for i, stop in enumerate(result['optimized_stops'], 1):
                f.write(f"{i:2d}. {stop}\n")
            
            f.write(f"\nOPTIMIZED FITNESS: {result['optimized_fitness']:.2f}\n")
    
    # Save summary file
    summary_file = output_dir / "Optimization_Summary.txt"
    with open(summary_file, 'w') as f:
        f.write("BUS ROUTE OPTIMIZATION SUMMARY\n")
        f.write("=" * 50 + "\n\n")
        f.write(f"Total Routes: {len(results)}\n")
        f.write(f"Routes Improved: {improved_routes}\n")
        f.write(f"Average Improvement: {avg_improvement:.1f}%\n\n")
        
        f.write("ROUTE-WISE IMPROVEMENTS:\n")
        f.write("-" * 30 + "\n")
        for route_id, result in sorted(results.items()):
            improvement = result['improvement_percent']
            status = "✓ IMPROVED" if improvement > 0 else "✗ NO IMPROVEMENT"
            f.write(f"Route {route_id:2d}: {improvement:6.1f}% {status}\n")
    
    print(f"\n📁 Detailed results saved to 'optimized_routes/' directory")
    print(f"   - Individual route files: Optimized_Route_X.txt")
    print(f"   - Summary: Optimization_Summary.txt")
