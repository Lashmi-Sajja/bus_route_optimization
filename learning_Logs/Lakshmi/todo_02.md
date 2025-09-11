# To-Do: Implement Simulated Annealing for VRP

### 1. Solution & Cost
- [ ] **Data Structures:** Define a structure to represent a `Solution` (a set of routes with their cost and load).
- [ ] **Cost Function:** Create a `calculate_cost(solution)` function that returns the total travel time.
- [ ] **Initial Solution:** Write a function to generate a random, valid starting solution that respects bus capacities.

### 2. Neighbor Generation
- [ ] **Create Neighbors:** Implement functions to create a "neighbor" solution by making a small, random change to the current one. Examples:
    - Move a stop to another route.
    - Swap two stops (within a route or between routes).
- [ ] **Validation:** Ensure all neighbor-generating moves are valid (i.e., do not violate capacity constraints).

### 3. Core Annealing Logic
- [ ] **SA Loop:** Build the main loop that runs until a stopping condition (e.g., temperature is low enough) is met.
- [ ] **Acceptance Logic:** Inside the loop:
    - Generate a neighbor and calculate its cost difference (`ΔC`).
    - Always accept better solutions (`ΔC < 0`).
    - Accept worse solutions with probability `P = exp(-ΔC / T)`.
- [ ] **Cooling:** Decrease the temperature (`T`) at the end of each iteration (e.g., `T *= 0.995`).

### 4. Execution
- [ ] **Main Script:** Write a script to load data, initialize the SA algorithm, and run the loop.
- [ ] **Track Best:** Keep track of the best solution found during the entire run.
- [ ] **Output:** Print the final, best solution with its routes, costs, and loads.
