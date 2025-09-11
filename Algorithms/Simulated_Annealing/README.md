# Simulated Annealing Solver for Bus Route Optimization

This module finds optimal bus routes for the CVRPTW problem using a Simulated Annealing metaheuristic.

## Structure

-   `/data`: Contains the input data (`unified_bus_network.json`).
-   `/src`: Contains the Python source code for the data loader, data structures, and the SA solver.
-   `/output`: Contains the final route solution (`sa_solution.json`).
-   `/visualizer`: Contains a standalone Streamlit application to visualize the solution.

## How to Run

1.  **Run Solver**: Execute the main script from within the `Simulated_Annealing` directory to generate a solution.
    ```bash
    python main.py
    ```

2.  **View Results**: The optimal routes will be saved in `output/sa_solution.json`.

3.  **Visualize**: Run the standalone visualizer application.
    ```bash
    streamlit run visualizer/app.py
    ```
