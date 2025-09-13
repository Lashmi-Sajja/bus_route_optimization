# Project Status: Bus Route Optimization using Clark-Wright Algorithm

## 1. Project Goal (Problem Statement)

The primary goal is to find an optimal set of bus routes that minimizes the overall travel time while ensuring all students are served.

**Key aspects:**
*   **Nodes:** Bus stops.
*   **Edges:** Travel cost (time) between *adjacent* stops.
*   **Demand:** Student count per stop.
*   **Objective:** Minimize overall travel time, serve all students.
*   **Constraints:** Fixed stop locations, routes and travel times are decision variables. Only travel times (not distances) are considered.

## 2. What was asked?

The user initially asked to:
*   Summarize the current state of the project.
*   Implement the Clark-Wright algorithm for bus route optimization.
*   Create a data visualization to show how the algorithm optimizes bus routes.
*   Set up the project with `uv`, `git`, `pyproject.toml`, `pytest`, and `black`.
*   Use student data from `First year.xlsx`, `Second year.xlsx`, `Third year.xlsx`, `Fourth year.xlsx`.
*   Use route data from `Route_6.xlsx` and `Route_13.xlsx`.
*   Optimize routes based on the combined student data and the stops from both routes.
*   The travel between stops is symmetric (same time in reverse).

## 3. Current Progress and Issues Faced

### 3.1. Project Setup
*   A Git repository has been initialized.
*   `pyproject.toml` has been created with `pytest` and `black` as dev dependencies, and `pandas`, `openpyxl` as main dependencies.
*   `uv` has been used to manage the virtual environment and install dependencies.
*   The project structure has been set up with `src/bus_optimisation` and `tests` directories.
*   Initial data loading and basic demand calculation functions are in place.

### 3.2. Data Loading and Preprocessing
*   All student data from `First year.xlsx`, `Second year.xlsx`, `Third year.xlsx`, and `Fourth year.xlsx` is loaded and combined.
*   Route data from `Route_6.xlsx` and `Route_13.xlsx` is loaded, and unique stops are combined.
*   **Issue 1: Stop Name Inconsistency in Demand Calculation.**
    *   The `Halt` names in student data are often more granular or slightly different from `Stop Name` in route data (e.g., "LINGAMPALLY(vijetha)" vs. "LINGAMPALLY").
    *   Current demand calculation relies on exact matches (after basic lowercasing and stripping whitespace). This leads to many stops having 0 demand, as students are not correctly mapped to the route stops.
    *   **Impact:** The optimization results are inaccurate because the demand at stops is not correctly reflected.
    *   **Proposed Solution:** A more robust mapping mechanism is needed (e.g., manual mapping, fuzzy matching, or external geographical data for precise matching). For now, we are proceeding with the current limited matching, acknowledging this limitation.

### 3.3. Travel Time Matrix Calculation
*   The `calculate_travel_time_matrix` function has been refined to:
    *   Calculate adjacent travel times from the cumulative `Time` column in route Excel files.
    *   Build a full all-pairs shortest path matrix using the Floyd-Warshall algorithm.
    *   **Issue 2: Floyd-Warshall Algorithm Behavior.**
        *   Initially, the matrix showed `inf` values for non-adjacent stops even after Floyd-Warshall, indicating a disconnected graph. This was due to not adding reverse paths.
        *   **Resolution:** Symmetric travel times (reverse paths) were added to the `adjacent_travel_times` before running Floyd-Warshall. The matrix now correctly shows finite values for all reachable pairs.

### 3.4. Clark-Wright Algorithm Implementation
*   The `ClarkWright` class has been implemented with `calculate_savings`, `get_route_for_stop`, `get_route_demand`, `is_depot_endpoint`, `can_merge_routes`, and `merge_routes` methods.
*   **Issue 3: Merging Logic Not Producing Expected Multiple Routes.**
    *   Despite multiple attempts to refine `can_merge_routes` and `merge_routes`, the algorithm consistently produces a single merged route containing all stops, even when `BUS_CAPACITY` is not a limiting factor.
    *   **Root Cause Analysis:**
        *   The `is_depot_endpoint` function, while logically correct for identifying depot-connected ends, might be interacting incorrectly with the `get_route_for_stop` function or the overall merging flow.
        *   The representation of `current_routes` as `[[Depot, Stop, Depot]]` might be making the merging logic overly complex and prone to errors in correctly identifying and manipulating the "outermost" points of routes.
    *   **Proposed Solution:** Refactor the `ClarkWright` class to use a simplified route representation where routes are just lists of stops (e.g., `[Stop1, Stop2, ...]`), and the depot is implicitly handled at the beginning and end for calculations and display. This should simplify the `is_endpoint` and `merge_routes` logic, making it easier to debug and ensure correct Clark-Wright behavior. This refactoring was attempted in the last step.

## 4. Next Steps

1.  **Re-verify Refactored Merging Logic:** Carefully re-examine the `can_merge_routes` and `merge_routes` functions with the simplified route representation. Trace the logic with a small example to pinpoint where the merging conditions are failing or where the routes are being incorrectly concatenated.
2.  **Address Stop Name Inconsistency:** Develop a more robust solution for mapping student halts to bus stops to ensure accurate demand calculation. This might involve manual review and correction of the data or implementing a fuzzy matching approach.
3.  **Implement Visualization:** Once the Clark-Wright algorithm produces sensible optimized routes, proceed with the data visualization as initially requested.
