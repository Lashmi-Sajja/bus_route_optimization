# How to Run the Simulated Annealing Solver

This document provides the commands to run the Simulated Annealing (SA) solver and visualize its output. All commands should be executed from the project's root directory.

---

### 1. Setup the Environment (First-Time Setup)

This command installs all necessary dependencies into the algorithm's dedicated virtual environment. You only need to run this once.

```bash
# From the project root
uv sync --directory ./Algorithms/Simulated_Annealing
```

### 2. Run the Solver

This command executes the main solver script. It will load the data, run the optimization, and save the final routes to `Algorithms/Simulated_Annealing/output/sa_solution.json`.

```bash
# From the project root
uv run python -m Algorithms.Simulated_Annealing.main
```

### 3. Run the Visualizer

After the solver has finished, run this command to view the results in your web browser.

```bash
# From the project root
uv run streamlit run Algorithms/Simulated_Annealing/visualizer/app.py
```

This will start the Streamlit server and provide a local URL (e.g., `http://localhost:8501`) to view the route map.
