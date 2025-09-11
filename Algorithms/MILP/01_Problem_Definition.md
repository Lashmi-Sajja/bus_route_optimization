# Bus Route Optimization: A MILP Formulation (CVRPTW)

This document outlines the mathematical model for the Bus Route Optimization problem, framed as a **Capacitated Vehicle Routing Problem with Time Windows (CVRPTW)** for a drop-off operation.

### 1. Objective Function

The primary goal is to **minimize the total travel time** by all buses combined.

-   Let `d_ij` be the travel time between location `i` and `j`.
-   Let `x_ijk` be a binary decision variable that is `1` if bus `k` travels from `i` to `j`, and `0` otherwise.

The objective is to:
**Minimize Σᵢ Σⱼ Σₖ (d_ij * x_ijk)**

### 2. Sets and Parameters

-   **V**: Set of all locations (stops + depot). Let the depot (College Campus) be `0`.
-   **S**: Set of all stops (V \ {0}).
-   **K**: Set of all buses.
-   **qᵢ**: Demand (number of students) at stop `i`.
-   **Cₖ**: Capacity of bus `k`.
-   **eᵢ, lᵢ**: The earliest and latest allowed arrival times for stop `i`.
-   **M**: A large constant for time window constraints.

### 3. Decision Variables

-   **x_ijk**: A binary variable. `1` if bus `k` travels directly from `i` to `j`; `0` otherwise.
-   **u_ik**: A continuous variable representing the cumulative load of bus `k` after visiting stop `i`.
-   **t_ik**: A continuous variable representing the arrival time of bus `k` at stop `i`.

### 4. Constraints

The solution must adhere to the following constraints:

1.  **Depart from Depot**: Every bus that is used must depart from the depot.
    -   `Σⱼ (x_0jk) ≤ 1` for each bus `k` in `K`.

2.  **Return to Depot**: Any bus that leaves the depot must eventually return, creating a closed loop.
    -   `Σᵢ (x_i0k) = Σⱼ (x_0jk)` for each bus `k` in `K`.

3.  **Serve All Stops**: Every stop must be visited exactly once by one bus.
    -   `Σₖ Σᵢ (x_ijk) = 1` for each stop `j` in `S`.

4.  **Flow Conservation**: If a bus enters a stop, it must also leave it.
    -   `Σᵢ (x_ijk) - Σⱼ (x_jik) = 0` for each stop `j` in `S` and each bus `k` in `K`.

5.  **Capacity Constraint & Sub-tour Elimination**: The total student load on a bus must not exceed its capacity. This constraint (Miller-Tucker-Zemlin) also eliminates sub-tours.
    -   `u_ik - u_jk + Cₖ * x_ijk ≤ Cₖ - q_j` for all stops `i, j` in `S` and each bus `k` in `K`.

6.  **Load Definition**: The cumulative drop-off count `u_ik` must be within valid bounds.
    -   `q_i ≤ u_ik ≤ Cₖ` for each stop `i` in `S` and each bus `k` in `K`.

7.  **Time Window Enforcement**: The arrival time at each stop must be within its allowed time window.
    -   `eᵢ ≤ t_ik ≤ lᵢ` for each stop `i` in `S` and bus `k` in `K`.

8.  **Time Progression**: Links the arrival times between consecutive stops.
    -   `t_ik + d_ij - M * (1 - x_ijk) ≤ t_jk` for all locations `i, j` in `V` and each bus `k` in `K`.