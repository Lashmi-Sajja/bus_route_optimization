# MILP Solver for Bus Route Optimization

This module finds the optimal bus routes using a Mixed-Integer Linear Programming (MILP) model.

## Structure

- **/data**: Contains input data (`.xlsx`) and processed data (`.json`).
- **/src**: Contains the Python source code for the data loader and solver.
- **/output**: Contains the final route solution and solver logs.
- **/visualizer**: Contains a standalone Streamlit application to visualize the solver's progress and results.

## How to Run

1.  **Prepare Data**: Populate the `data/input/mock_bus_routes.xlsx` file with your bus, stop, and time matrix information.
2.  **Run Solver**: Execute the main solver script to process the data and find the optimal routes.
    ```bash
    python3 src/main_solver.py
    ```
3.  **View Results**: The optimal routes will be saved in `output/optimal_routes.json`.
4.  **Visualize**: Run the standalone visualizer application to see the problem and solution rendered as a graph using NetworkX.
    ```bash
    streamlit run visualizer/visualizer_app.py
    ```
