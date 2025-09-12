# Errors and Solutions: Simulated Annealing Implementation

This document logs a key error encountered during the development of the SA solver.

---

### Negative Solution Cost

-   **Error:** The solver initially produced a negative cost (e.g., `-48.00`), which is logically impossible for a travel time calculation.

-   **Diagnosis:** The `time_matrix` in the project's `unified_bus_network.json` uses a value of `-1` to represent an invalid or infinite-distance path between two nodes. The first version of the `calculate_cost` function was incorrectly summing this value directly into the total route time, which improperly reduced the cost instead of penalizing the invalid path.

-   **Solution:** The `calculate_cost` function was modified to explicitly check for this case. If the travel time between two nodes is `-1`, a large penalty value (e.g., `10000`) is added to the route's cost. This ensures that any solution containing an invalid path is heavily penalized and quickly discarded by the annealing process.