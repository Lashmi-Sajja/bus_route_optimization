# Bus Route Optimization: A Heuristic Approach using the Clark-Wright Algorithm

This document outlines the conceptual model for the Bus Route Optimization problem using the Clark-Wright (Savings) Algorithm, a heuristic for solving the Capacitated Vehicle Routing Problem (CVRP).

### 1. Objective

The primary goal is to **minimize the total travel time** for the entire fleet of buses. The algorithm seeks to create a set of routes that serves all students efficiently without violating any constraints.

### 2. Core Entities & Data

-   **Depot**: The central point from which all buses start and to which they all return (e.g., the school).
-   **Stops**: The set of bus stops where students need to be picked up.
-   **Demand**: The number of students at each bus stop.
-   **Travel Time Matrix**: A matrix containing the travel time (cost) between every pair of locations (Depot and Stops).
-   **Buses**: The fleet of vehicles available.
-   **Bus Capacity**: The maximum number of students that each bus can hold.

### 3. Algorithm Logic

The Clark-Wright algorithm does not use decision variables in the way a mathematical model does. Instead, it uses a greedy, iterative approach based on the concept of "savings."

1.  **Initial State**: Assume every stop is served by a dedicated bus, creating an initial set of routes where each route is `Depot -> Stop i -> Depot`. This represents the most expensive possible solution.

2.  **Calculate Savings**: For every pair of stops `(i, j)`, calculate the savings in travel time that would be gained by merging their routes. The savings `s(i, j)` is calculated as:

    `s(i, j) = time(Depot, i) + time(Depot, j) - time(i, j)`

    This formula represents the travel time that is eliminated by going directly from stop `i` to `j` instead of returning to the depot in between.

3.  **Iterative Merging**:
    - Create a list of all possible savings, sorted in descending order.
    - Iterate through the sorted list. For each saving `s(i, j)`, attempt to merge the routes containing stops `i` and `j`.
    - A merge is performed only if it is feasible (i.e., it does not violate any constraints).

### 4. Constraints

The feasibility of a route merge is checked against the following constraints during the algorithm's execution:

1.  **Bus Capacity**: The total number of students on a merged route must not exceed the bus's capacity. When considering merging the routes for stop `i` and stop `j`, the condition `demand(route_i) + demand(route_j) <= Bus Capacity` must be met.

2.  **Route Adjacency**: The algorithm can only merge two routes if the stops being linked are at the ends of their current routes. For example, a route `Depot -> A -> B` and a route `Depot -> C -> D` cannot be merged using the saving between `A` and `C`.

3.  **Single Route per Stop**: A stop cannot belong to more than one route. The algorithm inherently handles this by modifying existing routes rather than creating new ones with duplicate stops.
