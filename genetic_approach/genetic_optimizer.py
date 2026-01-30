import random
import numpy as np
from typing import List, Tuple

class GeneticRouteOptimizer:
    def __init__(self, locations: List[Tuple[float, float]], population_size: int = 50, 
                 mutation_rate: float = 0.02, generations: int = 100):
        self.locations = locations
        self.population_size = population_size
        self.mutation_rate = mutation_rate
        self.generations = generations
        self.distance_matrix = self._calculate_distances()
    
    def _calculate_distances(self) -> np.ndarray:
        n = len(self.locations)
        distances = np.zeros((n, n))
        for i in range(n):
            for j in range(n):
                if i != j:
                    x1, y1 = self.locations[i]
                    x2, y2 = self.locations[j]
                    distances[i][j] = np.sqrt((x2-x1)**2 + (y2-y1)**2)
        return distances
    
    def _fitness(self, route: List[int]) -> float:
        total_distance = 0
        for i in range(len(route)):
            from_idx = route[i]
            to_idx = route[(i + 1) % len(route)]
            total_distance += self.distance_matrix[from_idx][to_idx]
        return 1 / (1 + total_distance)  # Higher fitness = shorter distance
    
    def _create_individual(self) -> List[int]:
        route = list(range(1, len(self.locations)))  # Exclude depot (0)
        random.shuffle(route)
        return [0] + route + [0]  # Start and end at depot
    
    def _crossover(self, parent1: List[int], parent2: List[int]) -> List[int]:
        # Order crossover (OX)
        start, end = sorted(random.sample(range(1, len(parent1)-1), 2))
        child = [-1] * len(parent1)
        child[0] = child[-1] = 0  # Depot
        child[start:end] = parent1[start:end]
        
        remaining = [x for x in parent2[1:-1] if x not in child]
        j = 0
        for i in range(1, len(child)-1):
            if child[i] == -1:
                child[i] = remaining[j]
                j += 1
        return child
    
    def _mutate(self, route: List[int]) -> List[int]:
        if random.random() < self.mutation_rate:
            # Swap two random cities (excluding depot)
            i, j = random.sample(range(1, len(route)-1), 2)
            route[i], route[j] = route[j], route[i]
        return route
    
    def optimize(self) -> Tuple[List[int], float]:
        # Initialize population
        population = [self._create_individual() for _ in range(self.population_size)]
        
        for generation in range(self.generations):
            # Calculate fitness
            fitness_scores = [self._fitness(individual) for individual in population]
            
            # Selection and reproduction
            new_population = []
            for _ in range(self.population_size):
                # Tournament selection
                parent1 = self._tournament_select(population, fitness_scores)
                parent2 = self._tournament_select(population, fitness_scores)
                child = self._crossover(parent1, parent2)
                child = self._mutate(child)
                new_population.append(child)
            
            population = new_population
        
        # Return best solution
        final_fitness = [self._fitness(individual) for individual in population]
        best_idx = np.argmax(final_fitness)
        return population[best_idx], 1/final_fitness[best_idx] - 1
    
    def _tournament_select(self, population: List[List[int]], fitness_scores: List[float]) -> List[int]:
        tournament_size = 3
        tournament_indices = random.sample(range(len(population)), tournament_size)
        tournament_fitness = [fitness_scores[i] for i in tournament_indices]
        winner_idx = tournament_indices[np.argmax(tournament_fitness)]
        return population[winner_idx]

# Example usage
if __name__ == "__main__":
    # Sample locations (depot + stops)
    locations = [(0, 0), (1, 2), (3, 1), (2, 4), (5, 3), (4, 6)]
    
    optimizer = GeneticRouteOptimizer(locations)
    best_route, total_distance = optimizer.optimize()
    
    print(f"Best route: {best_route}")
    print(f"Total distance: {total_distance:.2f}")
