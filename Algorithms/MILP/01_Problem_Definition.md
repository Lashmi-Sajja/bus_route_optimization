# Bus Route Optimization: A MILP Formulation (Open CVRP for Drop-Off)

This document outlines the mathematical model for the Bus Route Optimization problem, framed as an **Open Capacitated Vehicle Routing Problem (OCVRP)** for a student drop-off operation. In this model, routes start at the depot (College Campus) and end at the final drop-off location without returning to the depot, as the objective is to minimize total travel time for student transportation.

### 1. Objective Function

The primary goal is to **minimize the total travel time** by all buses combined.

-   Let `d_ij` be the travel time between location `i` and `j`.
-   Let `x_ijk` be a binary decision variable that is `1` if bus `k` travels from location `i` to `j`, and `0` otherwise.

The objective is to:
**Minimize Σᵢ Σⱼ Σₖ (d_ij * x_ijk)**

### 2. Sets and Parameters

-   **V**: Set of all locations (stops + depot). Let the depot (College Campus) be `0`.
-   **S**: Set of all stops (V \ {0}).
-   **K**: Set of all buses.
-   **qᵢ**: Demand (number of students to be dropped off) at stop `i`.
-   **Cₖ**: Capacity of bus `k`.

### 3. Decision Variables

-   **x_ijk**: A binary variable. `1` if bus `k` travels directly from location `i` to `j`; `0` otherwise.
-   **u_ik**: A continuous variable representing the cumulative number of students dropped off by bus `k` *after* visiting stop `i`.

### 4. Constraints

1.  **Depart from Depot**: Every bus that is used must depart from the depot.
    -   `Σⱼ (x_0jk) ≤ 1` for each bus `k` in `K`.

2.  **Serve All Stops**: Every stop must be visited exactly once by one bus.
    -   `Σₖ Σᵢ (x_ijk) = 1` for each stop `j` in `S`.

3.  **Flow Conservation**: If a bus enters a stop, it must also leave it, unless it is the last stop on its route. This is implicitly handled by the solver in an open VRP formulation. The fundamental constraint is that for any given stop, the number of incoming arcs for a bus must equal the number of outgoing arcs, except at the start and end of the tour.

4.  **Capacity Constraint & Sub-tour Elimination**: The total student load on a bus must not exceed its capacity. This constraint (Miller-Tucker-Zemlin) also prevents invalid sub-tours.
    -   `u_ik - u_jk + Cₖ * x_ijk ≤ Cₖ - q_j` for all stops `i, j` in `S` and each bus `k` in `K`.

5.  **Load Definition**: The cumulative drop-off count `u_ik` must be within valid bounds.
    -   `q_i ≤ u_ik ≤ Cₖ` for each stop `i` in `S` and each bus `k` in `K`.
