# Lakshmi's To-Do List: VRP with Google OR-Tools

This plan outlines the steps to solve the Vehicle Routing Problem (VRP) using the powerful `ortools` library. This approach will allow us to handle more complex constraints than our current script.

## Phase 1: Setup and Environment

- [ ] **Install `ortools` library:**
    - `uv pip install google-ortools`
    - `uv pip install pandas` (for data handling)

- [ ] **Create the main script:**
    - Create a new file, e.g., `ortools_solver.py`, to house the new implementation.

## Phase 2: Data Preparation

- [ ] **Define the Data Model:**
    - Create a Python dictionary or a simple class to hold all problem data: the time matrix, demands (student counts), bus capacities, and number of vehicles.

- [ ] **Load Data into the Model:**
    - Implement a function to populate the data model. For now, we can adapt the hardcoded data from `clark.py`. The goal is to have a single, clean data object.

## Phase 3: Build the OR-Tools Routing Model

- [ ] **Initialize the Model:**
    - Create an instance of the `RoutingIndexManager`, which translates between the solver's internal indices and our stop indices.
    - Create the main `RoutingModel` using the manager.

- [ ] **Define Callbacks:**
    - Create a `time_callback` function that the solver can use to look up the travel time between any two stops from our time matrix.
    - Create a `demand_callback` function for the solver to look up the student demand at any stop.

- [ ] **Add Constraints (Dimensions):**
    - **Time Dimension:**
        - Register the `time_callback`.
        - Add a "Time" dimension to track the cumulative travel time for each bus.
    - **Capacity Dimension:**
        - Register the `demand_callback`.
        - Add a "Capacity" dimension to track the cumulative student load on each bus, ensuring it doesn't exceed the bus capacity.

- [ ] **Set the Cost Function:**
    - Tell the solver that its primary goal is to minimize the travel time. This is done by setting the arc cost evaluator.

## Phase 4: Solve and Parse the Solution

- [ ] **Configure Search Parameters:**
    - Define the search strategy for the solver (e.g., `GUIDED_LOCAL_SEARCH`).

- [ ] **Execute the Solver:**
    - Call the `routing.SolveWithParameters()` method to find the solution.

- [ ] **Create a Solution Printer:**
    - Write a function that takes the `RoutingModel`, `RoutingIndexManager`, and the `solution` object.
    - This function will loop through each vehicle, extract the sequence of stops in its route, and print the results in a human-readable format, including the route, total time, and total student load.
