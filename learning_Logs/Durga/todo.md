# Durga's To-Do List: Algorithm Controller

### Day 1: Design & Collaboration

- [ ] **Design:** Define the main function or class that will serve as the entry point for the optimization process.
- [ ] **Design:** Outline the high-level sequence of operations:
    - Initialize routes (one per stop).
    - Get the sorted savings list.
    - Loop through savings to merge routes.
    - Store and return final routes.
- [ ] **Collaboration:** Meet with the **Data Foundation Team** (Ayushi & Harini) to finalize the interfaces for `Stop`, `Bus`, and `Route` objects.
- [ ] **Collaboration:** Meet with the **Algorithm Core Team** (Trupti & Pavani) to define the exact function signatures for:
    - `calculate_savings()`
    - `merge_routes()`

### Day 2: Core Implementation

- [ ] **Implement:** Create an efficient data structure (e.g., a dictionary) to track the active set of routes.
- [ ] **Implement:** Write the main control loop that iterates through the sorted savings list received from the Algorithm Core module.
- [ ] **Integrate:** Inside the loop, call the `merge_routes()` function.
- [ ] **Implement:** Add logic to enforce bus capacity constraints before approving a merge.
- [ ] **Implement:** Add logic to enforce route validity (endpoint merging) before approving a merge.
- [ ] **Implement:** Update the route tracking structure after each successful merge.

### Day 3: Validation & Finalization

- [ ] **Performance:** Analyze the main loop for any performance bottlenecks.
- [ ] **Collaboration:** Work with **Lakshmi (Local Search Optimizer)** to create a "hook" to pass the final routes to her `local_search.py` module for further improvement.
- [ ] **Implement:** Create a dedicated `validate_solution()` function that checks:
    - All stops are visited exactly once.
    - No bus capacities are exceeded.
- [ ] **Implement:** Calculate and log final performance metrics (e.g., total travel time, number of buses used).
- [ ] **Collaboration:** Work with **Avanti (Integration Lead)** to support end-to-end testing.
- [ ] **Documentation:** Write documentation for the main algorithm controller logic.
