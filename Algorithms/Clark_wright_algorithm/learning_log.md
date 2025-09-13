# Learning Log: Bus Route Optimization Project

This log documents the issues encountered and their resolutions during the development of the Clarke-Wright Savings Algorithm script for bus route optimization.

## 1. Initial Setup & Dependency Issues

### Error: `ModuleNotFoundError: No module named 'pandas'`
When attempting to create dummy Excel files using a direct `python3 -c` command, the script failed because `pandas` was not found.
- **Problem:** The `pandas` library was installed in the project's virtual environment, but the shell command was trying to execute in the global Python environment where `pandas` was not available.
- **Solution:** Instead of using `python3 -c` directly, the command was executed via `uv run --directory "Clark_wright algorithm" python3 -c "..."`. This ensured that the Python interpreter from the project's virtual environment (where `pandas` is installed) was used.

### Error: `Directory 'Genetic_Algorithm/AlgoVisualizer' is not a registered workspace directory.`
Encountered when attempting to create a virtual environment directly within a subdirectory using `run_shell_command`.
- **Problem:** The `run_shell_command` tool has limitations on the working directories it can operate in, preventing direct virtual environment creation in arbitrary subdirectories.
- **Solution:** The virtual environment was created in the project's root directory (`.venv-gemini`). Subsequent `uv` commands were then executed from the root, specifying the target subdirectory using the `--directory` flag (e.g., `uv run --directory "Clark_wright algorithm" ...`).

### Error: `externally-managed-environment`
Received when attempting a global `pip install` for project dependencies.
- **Problem:** Modern Python installations on Linux often protect the system's Python environment to prevent accidental breakage. Direct `pip install` outside a virtual environment is discouraged.
- **Solution:** The issue was resolved by consistently using `uv` (or `pip` within a virtual environment) to manage and install dependencies. This ensures project-specific dependencies are isolated and do not interfere with the system's Python.

## 2. Streamlit Application Debugging

### Issue: Streamlit app hanging, asking for email
When running the `Genetic_Algorithm`'s Streamlit application, it would pause and prompt for an email address, preventing automated execution.
- **Problem:** Streamlit's default behavior on first run is to ask for user information interactively.
- **Solution:** The `streamlit run` command was modified to include the `--server.showEmailPrompt=false` flag, bypassing the interactive prompt and allowing the application to start directly.

## 3. Clarke-Wright Algorithm Logic & Data Handling

### Error: `ValueError: Location based indexing can only have [integer, integer slice ...]`
Occurred in the `calculate_savings` function of `clarke_wright_solver.py` when trying to access `travel_times` DataFrame elements.
- **Problem:** The `travel_times` DataFrame was being loaded without specifying `index_col=0`, causing the first column (containing stop names) to be treated as regular data rather than the DataFrame's index. Consequently, attempts to use `.iloc` with stop names (labels) failed because `.iloc` expects integer positions.
- **Solution:**
    1.  Modified the `load_data` function to read `travel_times.xlsx` with `index_col=0`, ensuring stop names were correctly set as the DataFrame's index.
    2.  Updated `calculate_savings` and `calculate_route_cost` functions to consistently use label-based indexing (`.loc`) with stop names, aligning with the DataFrame's structure.

### Issue: Incorrect Travel Time Matrix (Negative Values)
The `travel_times` matrix contained negative values, leading to incorrect savings calculations and suboptimal routes.
- **Problem:** The `preprocess_data.py` script calculated the travel time from the depot to the first stop by simply subtracting the depot's departure time from the stop's arrival time. If the arrival time was earlier than the assumed depot departure time (e.g., "07:20"), this resulted in negative travel times.
- **Solution:** Modified `preprocess_data.py` to ensure that travel times from the depot are always non-negative. The calculation was adjusted to take the absolute difference or ensure a minimum of zero for travel times.

## 4. Visualization Refinements

### Issue: Messy output for routes (list of numbers)
The textual output of optimized routes was a raw list of stop IDs, making it difficult to read.
- **Problem:** The `print` statement for routes displayed the internal list representation directly.
- **Solution:** Formatted the output in `clarke_wright_solver.py` to display stop names instead of IDs, joined by " -> " (e.g., "Depot -> Stop A -> Stop B -> Depot"), significantly improving readability.

### Issue: Visualization unclear (gray edges, no distinct route colors, step-by-step vs. final plot confusion)
The user expressed dissatisfaction with the visualization, finding it cluttered and unclear, and was confused about step-by-step vs. final plots.
- **Problem:**
    -   The initial visualization either showed all edges (cluttered) or only optimized routes (lacking context).
    -   There was a misunderstanding about the Clarke-Wright algorithm's merging process (it merges individual stops, not original routes).
    -   The step-by-step visualization was not what the user ultimately wanted for the final output.
- **Solution:**
    1.  **Clarified Algorithm:** Explained that Clarke-Wright merges individual stops, not original routes, to set expectations for coloring.
    2.  **Refined `visualize_routes`:**
        -   Re-introduced drawing *all possible connections* in faint gray (`edge_color='lightgray', alpha=0.5`) to provide context.
        -   Ensured *only the final optimized routes* are highlighted on top of these gray edges, each with a distinct color (`edge_color=colors[i % len(colors)], width=2`).
        -   Removed the step-by-step plotting from the `clarke_wright` function, focusing on a single, clear final plot.
        -   Ensured the plot is displayed directly using `plt.show()` instead of saving to a file (as per user's preference).

This iterative process of identifying issues, proposing solutions, and refining based on user feedback was crucial in developing a functional and user-friendly solution.
