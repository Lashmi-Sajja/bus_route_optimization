# To-Do: Simulated Annealing for Bus Route Optimization (CVRPTW)

This plan is aligned with the project structure and goals. The main objective is to implement a Simulated Annealing (SA) solver to minimize total travel time for the Capacitated Vehicle Routing Problem with Time Windows (CVRPTW).

---

### Phase 1: Setup & Core Algorithm Logic

- [ ] **Project Structure:** Create a directory for the SA algorithm mirroring the `MILP` and `Genetic_Algorithm` structure:
    - `Algorithms/Simulated_Annealing/`
    - `Algorithms/Simulated_Annealing/src/` (for solver code)
    - `Algorithms/Simulated_Annealing/data/` (for input files)
    - `Algorithms/Simulated_Annealing/output/` (for results)
    - `Algorithms/Simulated_Annealing/visualizer/` (for Streamlit app)

- [ ] **Data Loader:** In `src/data_loader.py`, write functions to load data from the project's standard `.csv` files:
    - `stops.csv` (including student demand)
    - `buses.csv` (including capacity)
    - `time_matrix.csv`

- [ ] **Solution Representation:** Define a data structure for a `Solution` (e.g., a class or dict) that holds the set of all bus routes, total travel time (cost), and the load for each bus.

- [ ] **Initial Solution:** Implement a function to generate a random but *valid* initial solution. This solution must serve all stops and respect the initial capacity constraints of each bus.

- [ ] **Cost Function:** Create a `calculate_cost(solution)` function that computes the total travel time for all routes using the `time_matrix`.

---

### Phase 2: Implement the Simulated Annealing Solver

- [ ] **Neighbor Generation:** In `src/solver.py`, implement functions to generate "neighbor" solutions by applying small, random modifications. Key moves include:
    - **Reassigning a stop:** Move a single stop from one bus's route to another.
    - **Swapping stops (inter-route):** Swap two stops between two different routes.
    - **Swapping stops (intra-route):** Swap two stops within the same route.
    - **Validation:** Ensure every generated neighbor remains valid (i.e., does not violate bus capacity).

- [ ] **Core Annealing Loop:**
    - Implement the main SA loop that iterates until a stopping condition is met (e.g., temperature is very low or max iterations reached).
    - **Acceptance Probability:** Implement the core logic:
        - Always accept a neighbor solution if it's better (lower cost).
        - Accept a worse solution based on the probability `P = exp(-Δcost / Temperature)`.
    - **Cooling Schedule:** Implement a cooling schedule to gradually decrease the temperature (e.g., `T *= 0.995`).

- [ ] **Main Script:** Create a `main.py` to orchestrate the process:
    - Load data.
    - Generate an initial solution.
    - Initialize SA parameters (initial temperature, cooling rate).
    - Run the annealing loop, keeping track of the best solution found so far.
    - Save the final, best solution to `output/routes.json`.

---

### Phase 3: Visualization & Debugging

- [ ] **Visualizer App:** Create a `visualizer/visualizer_app.py` using Streamlit and NetworkX.
- [ ] **Functionality:** The app should:
    - Display the initial problem setup (depot and stops as nodes on a graph).
    - Visualize the routes of the **best solution found** in real-time as the SA algorithm runs.
    - Show key metrics dynamically: `Current Temperature`, `Current Cost`, and `Best Cost Found`.
    - Provide a simple, clear visualization of how the routes evolve.

---

### Phase 4: Documentation & Logging

- [ ] **Learning Log:** Maintain a `learning_log.md` inside `learning_Logs/Lakshmi/`. Document:
    - Errors encountered and how they were solved.
    - Analysis of the algorithm's complexity and performance.
    - Pros, cons, and key insights discovered about the SA approach for this problem.
- [ ] **README:** Create a `README.md` for the `Algorithms/Simulated_Annealing/` directory explaining the purpose of the module and how to run the solver and the visualizer.