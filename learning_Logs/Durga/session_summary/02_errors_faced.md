# Summary of Errors and Resolutions

This document logs the technical challenges encountered during the interactive session and the steps taken to resolve them.

### 1. Python Environment & Dependency Errors

*   **Error:** `python: command not found`
    *   **Resolution:** The system uses `python3` as the default command. All subsequent commands were updated to use `python3`.

*   **Error:** `ModuleNotFoundError: No module named 'ortools'`
    *   **Cause:** The necessary `ortools` library was not installed in the Python environment being used.
    *   **Resolution:** The immediate fix was to try using the project's Python virtual environment (`.venv`). However, this also failed, leading to the next error.

*   **Error:** `No module named pip` & Inability to create a new virtual environment.
    *   **Cause:** The Python virtual environment was found to be broken or incomplete. The underlying system package for creating virtual environments (`python3-venv`) was not installed.
    *   **Resolution:** This required a system-level fix. The user ran `sudo apt install python3.12-venv` to install the missing package. After this, I was able to successfully recreate the virtual environment and install all the project dependencies listed in `requirements.txt`.

### 2. Solver & Data Constraint Errors

*   **Error:** `No solution found!`
    *   **Cause:** This was the most significant challenge. The solver was unable to find a valid set of routes that satisfied all the rules (constraints) we gave it. The root cause was that the data constraints were too strict, making the problem mathematically impossible to solve.
    *   **Diagnosis:** This occurred because the `time_matrix` was very sparse (containing many "infinite" travel times), and the generated `time_windows` were too narrow for the limited route options.
    *   **Resolution:** To produce a valid output for demonstration, we temporarily **disabled the time window constraints** in `durga_solver.py`. This relaxed the problem enough for the solver to find a solution based only on capacity and travel time.

### 3. Scripting & Refactoring Errors

*   **Error:** `NameError` and `ReplaceError` during script modification.
    *   **Cause:** These were minor errors on my part during the process of refactoring `durga_solver.py`. They were caused by leaving dangling references to disabled code or having duplicated functions after a previous modification.
    *   **Resolution:** These were fixed by reading the file again to get its current state and then applying a correct `replace` operation.
