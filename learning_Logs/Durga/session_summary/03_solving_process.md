# VRP Solution Process with Google OR-Tools

This document outlines how the bus route optimization problem was solved using the backend script.

## How Google OR-Tools Was Used

The problem was modeled as a **Vehicle Routing Problem (VRP)**. Instead of writing a step-by-step algorithm, we used OR-Tools' declarative approach:

1.  **Data Modeling**: All necessary data (stops, student demands, bus capacities, and a complete time matrix) was consolidated into a single JSON file. We created `milp_return_scenario.json` for this purpose, based on the CSV files in the `Algorithms/MILP/data/input/` directory.

2.  **Solver Setup**: The `durga_solver.py` script was designed to read this JSON file. It uses OR-Tools' `RoutingIndexManager` and `RoutingModel` to build a model of the problem in memory.

3.  **Defining Constraints**: We programmatically added a **Capacity Constraint** using a `Capacity` dimension. This crucial rule ensures that the solver will never consider a route that overloads a bus.

4.  **Defining the Objective**: We told the solver that its primary goal was to **minimize the total travel time** of the entire fleet. This was done by setting the main "arc cost" for the model to the values from our time matrix.

5.  **Solving**: The `routing.SolveWithParameters()` method was called. This is the command that tells the OR-Tools engine to begin its highly optimized search for the best possible solution that honors all the defined constraints.

## What Was Solved

The backend process solved for the most efficient set of routes for a **return trip scenario**. It started with all students at the "College Campus" and found the optimal drop-off sequence for all other stops, using a fleet of 3 buses with varying capacities.

The final solution minimizes the total combined travel time of all buses while ensuring no bus exceeds its student capacity.

## Files Created

As part of this documentation process, the following files were created in this directory:

*   `01_milp_concept.md`
*   `02_errors_faced.md`
*   `04_final_output.md`
*   `05_output_explanation.md`
