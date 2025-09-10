# Bus Route Optimization: A MILP Formulation (Drop-Off Scenario)

This document outlines the mathematical model for the Bus Route Optimization problem, framed as a Capacitated Vehicle Routing Problem (CVRP) specifically for a **drop-off** operation.

### 1. Objective Function

The primary goal is to **minimize the total distance traveled** by all buses combined.

-   Let `d_ij` be the distance between location `i` and location `j`.
-   Let `x_ijk` be a binary decision variable that is `1` if bus `k` travels from location `i` to `j`, and `0` otherwise.

The objective is to:
**Minimize Σᵢ Σⱼ Σₖ (d_ij * x_ijk)**

### 2. Sets and Parameters

-   **V**: Set of all locations (stops + depot). Let the depot (College Campus) be location `0`.
-   **S**: Set of all stops (V \ {0}).
-   **K**: Set of all buses.
-   **qᵢ**: Demand (number of students to be dropped off) at stop `i`.
-   **Cₖ**: Capacity of bus `k`.

### 3. Decision Variables

-   **x_ijk**: A binary variable. `1` if bus `k` travels directly from location `i` to `j`; `0` otherwise.
-   **u_ik**: A continuous variable representing the cumulative number of students dropped off by bus `k` *after* visiting stop `i`.

### 4. Constraints

The solution must adhere to the following constraints:

1.  **Depart from Depot**: Every bus route must start at the depot.
    -   `Σⱼ (x_0jk) = 1` for each bus `k` in `K`.

2.  **Serve All Stops**: Every stop must be visited exactly once by one bus.
    -   `Σₖ Σᵢ (x_ijk) = 1` for each stop `j` in `S`.

3.  **Flow Conservation**: If a bus enters a stop, it must also leave it. A bus does not need to return to the depot after its last stop in a drop-off scenario.
    -   `Σᵢ (x_ijk) - Σⱼ (x_jik) = 0` for each stop `j` in `S` and each bus `k` in `K`.

4.  **Capacity Constraint**: The total number of students on a bus at any point cannot exceed its capacity. In a drop-off model, the bus starts full and the load decreases. The `u_ik` variable tracks the number of students *already dropped off*.
    -   `u_ik - u_jk + Cₖ * x_ijk ≤ Cₖ - q_j` for all stops `i, j` in `S` and each bus `k` in `K`. This is a standard formulation (Miller-Tucker-Zemlin) that both prevents sub-tours and models capacity.

5.  **Load Definition**: The cumulative drop-off count `u_ik` must be within valid bounds.
    -   `q_i ≤ u_ik ≤ Cₖ` for each stop `i` in `S` and each bus `k` in `K`.
