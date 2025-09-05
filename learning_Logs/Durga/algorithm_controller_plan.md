# Durga's Plan: OR-Tools Optimization Controller

## Day 1: Design OR-Tools Model & Data Integration

*   **Objective:** Create the high-level structure that will orchestrate the optimization process using Google OR-Tools.
*   **Tasks:**
    *   Define the main function or class that will serve as the entry point for the optimization process.
    *   Outline the sequence of operations:
        1.  Load data (stops, demands, time matrix, bus capacities, time windows) from the Data Foundation team.
        2.  Prepare and structure the data for the OR-Tools solver (e.g., creating the "passenger unit" transformation for split deliveries).
        3.  Build the routing model in OR-Tools, defining dimensions (capacity, time) and constraints.
        4.  Set the optimization objectives (e.g., minimize total travel time, add a global span cost for fairness).
        5.  Execute the solver.
        6.  Parse the solution from the solver into a human-readable format.
    *   Collaborate with the Data Foundation team to finalize data structures, including formats for time windows and bus capacities.
    *   Collaborate with Trupti (Algorithm Core) to understand the `ortools` implementation details from her `BRO` research.

## Day 2: Implement Core Solver Logic

*   **Objective:** Build the core logic for creating and running the OR-Tools routing model.
*   **Tasks:**
    *   Implement a `VRPSolver` class that encapsulates all `ortools` logic.
    *   Add the **Time Dimension** to track cumulative travel time for each bus.
    *   Add the **Capacity Dimension** to track the cumulative number of students on each bus.
    *   Implement hard constraints:
        *   Bus capacity.
        *   Stop-specific time windows.
        *   Setting the start and end depot for all routes.
    *   Define the optimization objectives:
        *   Set the primary arc cost to minimize total fleet travel time.
        *   Use `SetGlobalSpanCostCoefficient` on the time dimension to penalize imbalanced routes and promote student equity.

## Day 3: Solution Parsing and Validation

*   **Objective:** Translate the solver's output into an actionable plan and validate its correctness.
*   **Tasks:**
    *   Implement a `SolutionParser` class to read the `ortools` solution object.
    *   In the parser, reverse the "passenger unit" transformation by aggregating assignments at each stop to clearly show split deliveries.
    *   Develop a `validate_solution()` function that checks the final routes against all constraints (e.g., every stop is visited, no bus is over-capacity, time windows are respected).
    *   Calculate and log key performance metrics: total travel time, number of buses used, max student ride time, and bus utilization.
    *   Work with the "Testing & Integration Lead" (Avanti) to test the entire workflow.
    *   Document the final `ortools` orchestration logic.