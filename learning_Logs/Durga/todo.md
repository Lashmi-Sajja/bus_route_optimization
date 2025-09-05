# Durga's To-Do List: OR-Tools Optimization Controller

### Day 1: Design & Collaboration

- [ ] **Design:** Define the main class that will orchestrate the entire OR-Tools optimization pipeline.
- [ ] **Design:** Outline the high-level sequence of operations:
    - Load data.
    - Prepare data for the solver (e.g., passenger unit transformation).
    - Build the routing model and add constraints.
    - Execute the solver.
    - Parse and save the solution.
- [ ] **Collaboration:** Meet with the **Data Foundation Team** (Ayushi & Harini) to finalize the data models for stops, buses, and time windows required by `ortools`.
- [ ] **Collaboration:** Meet with the **Algorithm Core Team** (Trupti & Pavani) to review their `ortools` modeling approach and define interfaces.

### Day 2: Core Implementation

- [ ] **Implement:** Create the `VRPSolver` class to encapsulate the `ortools` routing model.
- [ ] **Integrate:** Write the main control loop that loads data and passes it to the solver.
- [ ] **Implement:** Add the Time and Capacity dimensions to the routing model.
- [ ] **Implement:** Add logic to enforce all hard constraints (capacity, time windows, depot).
- [ ] **Implement:** Set the primary optimization objective (minimize total travel time) and the secondary objective for route balancing (global span cost).

### Day 3: Validation & Finalization

- [ ] **Collaboration:** Work with **Lakshmi (Local Search Optimizer)** to tune the solver's search parameters and cost coefficients to balance efficiency and fairness.
- [ ] **Implement:** Create a dedicated `SolutionParser` class to translate the solver's output into a clean, usable format.
- [ ] **Implement:** Create a `validate_solution()` function that checks:
    - All stops are visited across all routes.
    - No bus capacities are exceeded.
    - All time window constraints are met.
- [ ] **Implement:** Calculate and log final performance metrics (total travel time, max student ride time, number of buses used).
- [ ] **Collaboration:** Work with **Avanti (Integration Lead)** to support end-to-end testing.
- [ ] **Documentation:** Write documentation for the main OR-Tools controller logic.