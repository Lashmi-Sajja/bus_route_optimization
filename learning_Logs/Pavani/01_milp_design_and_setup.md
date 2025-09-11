# Learning Log: MILP Design and Project Setup

This log documents the key learnings and design decisions made during the initial setup of the MILP-based bus route optimization project.

### 1. Problem Definition: From Vague to Precise

-   **Initial Problem**: The initial goal was to solve a "Bus Route Optimization" problem, which is a broad objective.
-   **Refined Definition**: We have formally defined this as a **Capacitated Vehicle Routing Problem (CVRP)**. More specifically, we are tackling the **drop-off scenario**, where all buses start at a central depot (College Campus) and deliver students to various stops.
-   **Key Objective**: The primary business goal is to achieve the highest **accuracy** in finding the most efficient routes, prioritizing solution quality over computation speed. The main objective function is to **minimize total travel time**.

### 2. Algorithm Selection: Why MILP?

-   **Genetic Algorithm (GA)**: Initially considered and is a valid heuristic for large-scale routing problems. However, it does not guarantee finding the absolute best solution.
-   **Google OR-Tools**: Recognized as a powerful, industry-standard library that provides excellent, near-optimal solutions very quickly.
-   **Mixed-Integer Linear Programming (MILP)**: Selected as the starting algorithm because it is an **exact optimization method**. For a problem of our current scale (3 buses, ~45 stops), MILP is the only method that can **guarantee a provably optimal solution**, which aligns perfectly with our primary goal of accuracy.

### 3. Architectural Principle: Separation of Concerns

To ensure the project is scalable, maintainable, and easy to debug, we have adopted a strict **separation of concerns** policy. The project is divided into three independent modules:

1.  **Data Pipeline (`/src/data_loader.py`)**: A dedicated module responsible for reading raw input data (from CSV files) and transforming it into a clean, consistent format for the solver.
2.  **Solver Core (`/src/milp_model.py`, `/src/main_solver.py`)**: This module's only job is to implement the mathematical model and execute the optimization. It is completely decoupled from the data sources and the visualization.
3.  **Standalone Visualizer (`/visualizer/visualizer_app.py`)**: A separate Streamlit application that reads the output of the solver. Its sole purpose is to visualize the results. It has no knowledge of the solver's internal logic.

This design allows us to modify or even replace any single component (e.g., swap the MILP solver for a GA, or change the visualization method) without affecting the other parts of the system.

### 4. Visualization Strategy: Explaining the "How"

-   **Requirement**: The visualization must not only show the final result but also provide insight into **how the algorithm works**.
-   **Tool**: **NetworkX** was chosen as the ideal library for this, as it naturally represents the problem as a graph of nodes (stops) and edges (routes).
-   **Implementation**: The visualizer will be a "visual debugger" that shows:
    1.  The initial state of the problem (all stops, no routes).
    2.  The step-by-step progress of the MILP solver by reading its log file and displaying the improving "incumbent" solutions.
    3.  The final, optimal routes, with each bus's path clearly distinguished by color.

This approach turns the visualization from a simple report into a powerful tool for analysis and debugging.
