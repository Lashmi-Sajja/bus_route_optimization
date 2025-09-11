# Simulated Annealing (SA)

Simulated Annealing is a probabilistic optimization algorithm used to find the global optimum in a large search space. It's inspired by the annealing process in metallurgy.

### Core Idea: Escaping Local Optima

The main challenge in optimization is getting stuck in a **local optimum**. SA overcomes this by sometimes accepting solutions that are worse than the current one, allowing it to "escape" these traps and explore more of the solution space.

### Key Components

1.  **Solution (`s`):** A single, complete configuration of the problem (e.g., a specific set of bus routes).
2.  **Cost Function (`C(s)`):** A function to be minimized, like `total travel time`.
3.  **Neighbor (`s'`):** A new solution created by making a small, random change to the current solution.
4.  **Temperature (`T`):** A parameter that starts high and is gradually lowered. It controls the probability of accepting a worse solution.
    *   **High `T`:** Exploratory phase; worse solutions are more likely to be accepted.
    *   **Low `T`:** Exploitative phase; only better solutions are consistently accepted.

### The Algorithm

1.  **Initialize:** Generate a random solution `s_current` and set a high initial temperature `T`.
2.  **Loop & Decide:**
    *   Generate a new neighbor solution, `s_neighbor`.
    *   Calculate the cost difference: `ΔC = C(s_neighbor) - C(s_current)`.
    *   If the new solution is better (`ΔC < 0`), **always accept it**.
    *   If it's worse (`ΔC ≥ 0`), **accept it with a probability `P = exp(-ΔC / T)`**.
3.  **Cooling:** Periodically reduce the temperature `T` according to a cooling schedule.
4.  **Terminate:** Stop when `T` is near zero or after a set number of iterations. The final solution is the best one found.

### Why It Works

By allowing controlled "uphill" moves, SA can jump out of local optima and explore the search space much more effectively than a simple greedy algorithm, increasing the chances of finding the true global minimum.