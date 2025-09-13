# Implementation Plan: Constraints and Solution Processing

This document provides a detailed plan for implementing the constraint and solution processing modules for the modular solver.

---

## Data Contracts

### Data Object Structure
The `data` object must contain:
- `data['vehicle_capacities']`: List of integers representing capacity for each vehicle
- `data['demands']`: List of integers representing demand at each location
- `data['locations']`: List of location coordinates/names
- `data['distance_matrix']`: 2D array of distances between locations

### Function Signatures
```python
def add_capacity_constraint(routing, data, manager) -> None
def process_and_print_solution(data, manager, routing, solution) -> dict
```

---

## Task 1: Constraint Module (Person 4)

**Objective:** Create a self-contained Python module responsible for adding all routing constraints to the model. This isolates constraint logic and makes the model easier to configure and extend.

**File to Create:** `modular_solver/constraints.py`

### Steps:

1.  **Create the `constraints.py` file.**
2.  **Define the function `add_capacity_constraint`** that accepts `routing`, `data`, and `manager` as arguments.
3.  **Add input validation** to ensure required keys exist in the data object and handle missing data gracefully.
4.  **Implement the `demand_callback`** inside this function. This nested function will read the demand for each location from the `data` model.
5.  **Register the callback** with the routing model using `routing.RegisterUnaryTransitCallback()`.
6.  **Add the capacity dimension** to the model using `routing.AddDimensionWithVehicleCapacity()`. This uses the registered callback to enforce that no vehicle's load exceeds its capacity.

### Testing Strategy:
- Create `test_constraints.py` to verify capacity constraints work correctly
- Test edge cases: empty demands, missing data keys, zero capacity vehicles
- Verify constraint is properly registered with routing model

---

## Task 2: Solution Processor Module (Person 6)

**Objective:** Create a module that takes the raw `solution` object from the solver and transforms it into a human-readable report. This separates the core solving logic from the presentation logic.

**File to Create:** `modular_solver/solution_processor.py`

### Steps:

1.  **Create the `solution_processor.py` file.**
2.  **Define the function `process_and_print_solution`** that accepts `data`, `manager`, `routing`, and `solution`.
3.  **Add validation** to ensure solution exists and is valid before processing.
4.  **Iterate through each vehicle** in the solution.
5.  For each active route, **iterate through the sequence of stops**.
6.  **Use a dictionary to aggregate student counts.** The model sees each student as a separate "node"; this step is crucial for converting that back to a physical stop with a total number of students.
7.  **Format and print the final route,** including the sequence of stops, total students, and total travel time.
8.  **Return structured data** as a dictionary for potential API usage or further processing.

### Testing Strategy:
- Create `test_solution_processor.py` to verify output formatting
- Test with empty solutions, single vehicle routes, and multi-vehicle scenarios
- Validate aggregation logic for student counts
- Ensure proper error handling for invalid solution objects