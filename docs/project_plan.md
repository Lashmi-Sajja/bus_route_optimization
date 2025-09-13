# Project Plan: Modularizing the Comprehensive Solver

The goal is to refactor the monolithic `comprehensive_solver.py` into a modular application. Each module will have a specific responsibility, allowing for parallel development and easier maintenance.

### Person 1: Data Abstraction Layer
*   **Responsibility**: Isolate all data loading and initial parsing.
*   **Task**: Create a `data_loader.py` module. This module will be solely responsible for reading the `unified_bus_network.json` file and structuring its contents into a clean, predictable Python object (e.g., a dictionary or a custom data class). It should handle file I/O and basic data validation.

### Person 2: Demand Transformation Module
*   **Responsibility**: Handle the "passenger unit" logic.
*   **Task**: Create a `demand_transformer.py` module. This module will take the initial data from the `data_loader` and perform the "split delivery" transformation. It will generate the expanded demand list, the new time matrix, and the mapping from new "passenger unit" nodes back to their physical stops.

### Person 3: Core Routing Model Setup
*   **Responsibility**: Initialize the OR-Tools routing model.
*   **Task**: Create a `routing_model_builder.py` module. This module will accept the transformed data, create the `RoutingIndexManager` and `RoutingModel`, and register the primary cost function (the transit callback for travel time).

### Person 4: Constraint Management
*   **Responsibility**: Define and manage all routing constraints.
*   **Task**: Create a `constraints.py` module. This module will contain functions to add various constraints to the model. The first task is to move the existing capacity constraint logic into a dedicated function within this file. This modular approach will make it simple to add new constraints (like time windows) in the future.

### Person 5: Solver Configuration and Execution
*   **Responsibility**: Configure and run the OR-Tools solver.
*   **Task**: Create a `solver.py` module. This module will contain a function that takes the configured routing model, sets the search parameters (e.g., first solution strategy, local search metaheuristic), and executes the solver. This isolates the search and optimization logic.

### Person 6: Solution Processing and Output
*   **Responsibility**: Parse, format, and present the final solution.
*   **Task**: Create a `solution_processor.py` module. This module will take the raw solution from the solver and process it into a human-readable format. It will handle the aggregation of "passenger units" back into student counts per stop and print the final routes, times, and loads. The logic from the original `print_solution` function will be moved here.

### Person 7: Integration and Main Controller
*   **Responsibility**: Orchestrate the entire workflow.
*   **Task**: Refactor the main `comprehensive_solver.py` script to act as a controller. This script will import the other modules and call their functions in the correct sequence: load data, transform it, build the model, add constraints, solve, and process the solution. This person will ensure all modules integrate correctly and will manage the overall application flow.
