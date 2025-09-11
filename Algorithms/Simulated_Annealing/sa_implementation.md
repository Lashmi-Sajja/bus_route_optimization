# Simulated Annealing: A Concise Implementation Plan

This document outlines a clear and concise plan for building a Simulated Annealing (SA) solver for the bus route optimization problem (CVRPTW).

---

### 1. Solution & Cost

-   **What is a "Solution"?** A solution is one complete assignment of stops to all buses, forming a set of routes.
-   **How is a Solution Scored?** We use a **cost function**. The lower the cost, the better the solution.
    -   The primary cost is **total travel time**.
    -   We add **large penalties** to the cost for breaking rules, ensuring the final solution is valid. The two main rules are:
        1.  **Capacity:** A bus route's total student load cannot exceed its capacity.
        2.  **Time Windows:** A bus must arrive at a stop within its designated time window.

### 2. The Annealing Process

The algorithm works by starting with an initial solution and iteratively trying to improve it.

1.  **Initial Solution:** We will generate a good starting point using a **greedy "nearest-neighbor" approach**, which is much more effective than starting randomly.

2.  **Generating Neighbors:** The algorithm explores new solutions by making small, random changes ("moves") to the current solution, such as:
    -   Moving a stop to a different route.
    -   Swapping two stops within a route or between two routes.

3.  **Acceptance Logic:**
    -   If a new neighbor solution has a lower cost, it is **always accepted**.
    -   If it has a higher cost, it might still be accepted based on a probability that decreases as the "temperature" cools down. This allows the algorithm to escape local optima and find a better overall solution.

4.  **Cooling:** The "temperature" starts high and is gradually lowered, making the algorithm less likely to accept bad moves over time.

### 3. Key Technical Considerations

-   **Logical Routes:** The time matrix will be treated as **asymmetric (directed)** to prevent routes that appear illogical (e.g., backtracking).
-   **Parameter Tuning:** The performance of SA depends on its parameters (e.g., initial temperature, cooling rate). These will be tuned experimentally to find a good balance between solution quality and runtime.
-   **Visualization:** A Streamlit visualizer will be built to show the algorithm's progress and the final routes on a map, which is essential for debugging and analysis.
