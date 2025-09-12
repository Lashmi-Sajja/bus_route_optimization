# Explanation of the JSON Output

The `routes.json` file is the final, actionable output from the optimization process. It provides a clear and structured plan that can be used for reporting or as an input to a front-end application.

## How Google OR-Tools Produces the Output

Google OR-Tools is the core engine that generates this solution. Our script, `durga_solver.py`, acts as the interface to this engine. It feeds the data (stops, buses, time matrix) into the OR-Tools model and configures the rules (constraints). When we execute the solver, it performs a complex search to find a solution that meets all the rules while being as optimal as possible. The final JSON is a direct translation of the successful solution found by the solver.

## Breakdown of the Output Structure

Here is a detailed explanation of each part of the JSON output:

*   `"objective_value_minutes": 2252`
    *   This is the primary score of the solution. It represents the **total combined travel time of all buses in minutes**. The solver's main goal was to make this number as low as possible.

*   `"routes": [ ... ]`
    *   This is a list, where each element inside the `[]` represents the complete plan for one bus.

*   `"vehicle_id": 0`
    *   The unique identifier for the bus that will follow this specific route. In our case, the solver determined that `vehicle_id: 0` and `vehicle_id: 2` should be used, while vehicle 1 was not needed.

*   `"total_load": 53`
    *   The total number of students assigned to this bus for its entire route. This number will not exceed the vehicle's capacity.

*   `"stops": [ ... ]`
    *   This is a list of the stops the bus must visit. **The order of stops in this list is the optimized route sequence** that the solver calculated.

*   `"stop_name": "Kukatpally"`
    *   The name of the stop to visit.

*   `"students_picked_up": 4`
    *   The number of students to be picked up or dropped off at that specific stop. In our return trip scenario, this represents the number of students to drop off.
