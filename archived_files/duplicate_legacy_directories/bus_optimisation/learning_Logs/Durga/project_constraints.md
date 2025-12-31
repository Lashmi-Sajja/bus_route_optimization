# Project Constraints Focus List

This file lists the key constraints and objectives to be modeled in Google OR-Tools for the bus route optimization project. This serves as a checklist for the development team.

---

## 1. Hard Constraints (Must-Haves for a Valid Solution)

These rules absolutely cannot be broken. The solver is configured to discard any solution that violates them.

-   **CONSTRAINT:** Capacity Constraint
    -   **RULE:** The total number of students assigned to a bus cannot exceed its defined seating capacity.
    -   **IMPLEMENTATION:** Use a 'Capacity' dimension. The demand for each stop will be based on the "passenger unit" transformation (1 per student).

-   **CONSTRAINT:** Coverage Constraint
    -   **RULE:** Every stop with a non-zero number of students must be visited by a bus.
    -   **IMPLEMENTATION:** The solver handles this by default. Any node with a demand greater than zero must be part of a route in a valid solution.

-   **CONSTRAINT:** Time Window Constraint
    -   **RULE:** A bus must arrive at each stop within the specified time window (e.g., between 8:00 AM and 8:15 AM).
    -   **IMPLEMENTATION:** Use a 'Time' dimension and set the `(earliest_time, latest_time)` window for each stop node.

-   **CONSTRAINT:** Depot Constraint
    -   **RULE:** Every bus route must start at the depot and end at the depot.
    -   **IMPLEMENTATION:** This is a standard part of setting up the `RoutingIndexManager` and `RoutingModel`.

---

## 2. Soft Constraints (Optimization Objectives)

These are the goals the solver is trying to achieve. It finds the best possible solution that satisfies all the hard constraints, according to these objectives.

-   **OBJECTIVE:** Minimize Total Travel Time (Primary)
    -   **GOAL:** Reduce the sum of travel times across all bus routes to make the entire fleet as efficient as possible.
    -   **IMPLEMENTATION:** Set the main arc cost for the routing model using the travel time matrix. This is the default and primary goal for the solver.

-   **OBJECTIVE:** Minimize Maximum Student Ride Time (Fairness)
    -   **GOAL:** Ensure no single student has an unfairly long journey by making all route durations as balanced as possible.
    -   **IMPLEMENTATION:** Set a high `SetGlobalSpanCostCoefficient` on the 'Time' dimension. This adds a penalty for solutions with a large difference between the shortest and longest routes, forcing the solver to find more equitable solutions.

---

## 3. Modeling-Specific Constraints

This is a key part of our specific implementation strategy.

-   **CONSTRAINT:** Split Deliveries
    -   **RULE:** Allow a single stop with high demand to be serviced by more than one bus.
    -   **IMPLEMENTATION:** Use the "passenger unit" transformation. A stop with N students is modeled as N individual nodes at the same location, each with a demand of 1. The solver can then assign these individual nodes to different vehicles.