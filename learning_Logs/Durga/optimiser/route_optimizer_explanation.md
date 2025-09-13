# Detailed Explanation of `durga_solver.py`

## Overall Purpose

The script `durga_solver.py` is the heart of the optimization engine. Its job is to:
1.  Read a JSON file describing a specific routing scenario (stops, students, buses, travel times).
2.  Build a mathematical model of this scenario using Google OR-Tools.
3.  Define the project's rules (constraints) and goals (objectives) within that model.
4.  Tell the OR-Tools solver to find the most efficient set of routes that follow all the rules.
5.  Format the solver's output into a clean, human-readable JSON file.

---

## 1. `create_data_model(file_path)`: The Data Preparation Hub

This function is responsible for loading the raw data and transforming it into a format the OR-Tools solver can understand.

*   **Loading Base Data:** It starts by loading the `stop_names`, `base_demands` (student counts per stop), and `base_time_matrix` from the input JSON file.
*   **"Passenger Unit" Transformation (Handles the "Split Deliveries" Constraint):** This is the most critical part of the data preparation. To allow a single busy stop to be served by multiple buses, the model breaks down large demands.
    *   Instead of one stop with a demand of 30 students, this code creates 30 individual "passenger nodes" at that same location, each with a demand of `1`.
    *   The solver is now free to assign these 30 individual units to different buses, thus achieving a "split delivery."
*   **Rebuilding Data Structures:** It creates new data structures (`data['demands']`, `data['time_matrix']`, etc.) based on this "passenger unit" model. The new time matrix, for example, is much larger to account for all the new passenger nodes.
*   **Loading Vehicle Data:** Finally, it loads the number of available vehicles (`num_vehicles`), their individual capacities (`vehicle_capacities`), and the depot location.

---

## 2. `main(data_file_path)`: The Main Orchestrator

This function executes the entire optimization process from start to finish.

*   **Step 1-3: Initialization:**
    *   It calls `create_data_model()` to get the prepared data.
    *   It creates a `RoutingIndexManager`, an OR-Tools utility that helps manage the indices of stops and vehicles.
    *   It creates the main `RoutingModel` object, which is where the entire problem will be defined.

*   **Step 4: Defining the Primary Objective (Minimize Total Travel Time):**
    *   The `time_callback` function is defined to tell the solver the travel time between any two nodes by looking it up in the `time_matrix`.
    *   `routing.SetArcCostEvaluatorOfAllVehicles(...)` sets this callback as the primary cost. This tells the solver its main goal is to **minimize the sum of travel times across all buses**, making the fleet as efficient as possible. This fulfills the **"Minimize Total Travel Time"** objective.

*   **Step 5: Enforcing the "Capacity Constraint":**
    *   The `demand_callback` function is defined to tell the solver the demand at each node (which is always `1` due to the passenger unit transformation).
    *   `routing.AddDimensionWithVehicleCapacity(...)` uses this callback to create a "Capacity" dimension. This is a **hard constraint** that ensures the cumulative load on any bus route never exceeds the bus's specified capacity.

*   **Step 6 & 7 (Commented Out): The Disabled Constraints:**
    *   The code blocks for the **"Time Window Constraint"** and the **"Fairness Objective"** are currently disabled (commented out).
    *   As noted in your logs (`02_errors_faced.md`), this was done because the initial data and time windows were so strict that no solution was possible.
    *   If enabled, the "Time Window" dimension would enforce that each stop is visited within a specific time frame (e.g., 8:00-8:15 AM), and the "Fairness Objective" (`SetGlobalSpanCostCoefficient`) would penalize solutions with imbalanced route lengths to ensure no student has an unfairly long ride.

*   **Step 8-10: Solving and Saving:**
    *   `DefaultRoutingSearchParameters()` are set to guide the solver. It uses `PATH_CHEAPEST_ARC` to find a first solution quickly and `GUIDED_LOCAL_SEARCH` to intelligently improve upon it.
    *   `routing.SolveWithParameters(...)` is the command that kicks off the actual search for the optimal solution.
    *   If a solution is found, it calls `solution_to_json()` to process the results and saves them to `routes.json` in the backend output folder.

---

## 3. `solution_to_json(...)`: The Solution Formatter

This function translates the raw, technical output from the solver into the final, structured JSON.

*   **Reverse Transformation:** Its key job is to reverse the "passenger unit" transformation. It iterates through the solver's solution, which consists of routes visiting individual passenger nodes.
*   **Stop Aggregation:** It uses a dictionary (`stop_aggregation`) to group the passenger nodes back together. If the solver assigned 10 passenger units from "Stop A" to Bus 1, this logic counts them up and reports that Bus 1 picks up 10 students from "Stop A".
*   **Formatting:** It builds the final JSON structure with the objective value, and for each route, the vehicle ID, the final ordered list of stops, the students per stop, and the total load.
