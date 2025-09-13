# Learning Log: Building a Simulated Annealing Solver

This document captures the key lessons learned while building the Simulated Annealing (SA) solver. It's written for beginners to understand the process, the algorithm, the challenges, and the solutions.

---

### 1. How Simulated Annealing Works (The Core Idea)

Before building, we first had to understand the algorithm. At its heart, Simulated Annealing (SA) is a clever way to find the best solution among many possibilities.

Imagine you are blindfolded in a hilly landscape and want to find the lowest point. A simple approach would be to always walk downhill. But this might lead you to a small valley (a **local optimum**) instead of the absolute lowest point on the entire map (the **global optimum**).

SA solves this with a simple but powerful trick: it sometimes allows itself to walk *uphill* to get out of a small valley and explore the wider landscape. 

-   **Temperature:** It starts with a high "temperature," where it's very willing to take uphill steps and explore randomly.
-   **Cooling:** As the algorithm runs, the temperature gradually "cools down," making it less and less likely to accept a worse solution.
-   **The Goal:** By the end, it has explored a wide area and settled into what is hopefully the true lowest point.

### 2. Why Simulated Annealing for This Problem?

It's important to understand why SA is a good choice for the bus route optimization problem described in the `01_Problem_Statement.txt`.

-   **It's an Optimization Algorithm:** The problem's main goal is to **minimize total travel time**. SA is specifically designed for these kinds of minimization problems.

-   **It's Good for Complex Problems:** With many stops and buses, the number of possible route combinations is astronomical. Trying to check every single one would be impossible. SA is a **metaheuristic**, which is a fancy way of saying it's a clever strategy to find a very good solution in a reasonable amount of time without checking everything.

-   **It Handles Constraints Well:** The problem has constraints, like bus capacity. SA handles these elegantly through its **cost function**. As we saw with the "Negative Cost" bug fix, we can teach the algorithm to follow constraints by adding penalties to the cost for breaking them. This makes it easy to add more constraints later on.

### 3. The Power of Planning (and Self-Correction)

Our first step wasn't writing code, but writing a plan. We created a `todo_02.md` to outline the steps. Then, we immediately wrote a `todo_02_critique.md` to find flaws in our own plan.

-   **Key Learning:** It's much easier to fix a mistake in a plan than it is to fix it in code. The critique immediately highlighted a major gap: we had forgotten to include **Time Window** constraints, which was a core requirement. Planning and reviewing saved us from building the wrong thing.

### 3. Build and Test in Small, Logical Pieces

We didn't write all the code at once. We built the system piece by piece, which made it easier to manage and debug.

1.  **Create the Structure:** We first created all the necessary folders (`src`, `data`, `output`). This is like setting up your workshop before you start building.
2.  **Handle the Data:** We wrote the `data_loader.py` and `data_structures.py` first. This ensured we could correctly load and represent our data before trying to solve anything.
3.  **Build the Engine:** We then created the main `solver.py` with the core SA logic.

-   **Key Learning:** Building incrementally makes it much easier to find and fix problems. If we had written everything at once, it would have been much harder to know where a bug was coming from.

### 4. The "Negative Cost" Bug: Understand Your Data

We hit a strange bug where the solver reported a negative cost, which shouldn't be possible for travel time.

-   **The Problem:** The `time_matrix.json` file used `-1` to mean "you can't travel between these two stops."
-   **The Mistake:** Our first version of the `calculate_cost` function added this `-1` directly to the total time, making the route seem "cheaper" when it was actually invalid.
-   **The Fix:** We updated the function to check for `-1`. If it finds an invalid path, it adds a **huge penalty** to the cost instead. This teaches the algorithm to avoid broken paths.
-   **Key Learning:** A solver is only as smart as the data you give it. You must understand what every value in your dataset means.

### 5. Using Penalties to Enforce Constraints

Our problem has strict constraints, like bus capacity and time windows. How do we teach the algorithm to follow them?

-   **The Strategy:** Instead of writing complex code to prevent the algorithm from ever breaking a constraint, we use a simpler and often more effective method: **penalties**.
-   **How it Works:** In the `calculate_cost` function, if a route is over capacity or misses a time window, we add a large value to its total cost. The algorithm, in its search for the lowest cost, naturally learns to avoid these penalized solutions.
-   **Key Learning:** Penalties are a powerful and flexible way to guide an optimization algorithm toward valid solutions without making the code overly complex.

### 6. Visualizing the Solution with Streamlit

Once our solver produces a solution, we need a way to understand it. A long list of stops and routes in a JSON file isn't very intuitive. This is where Streamlit comes in.

-   **What it is:** Streamlit is a Python library that makes it easy to build and share interactive web apps. It's perfect for creating simple dashboards and visualizers for data projects like ours.
-   **How We Use It:** Our `visualizer/app.py` is a Streamlit app. It reads the `sa_solution.json` output file and uses the `networkx` library to draw a graph of the bus routes. This turns the raw data into a visual map, which is essential for debugging and seeing if the routes make logical sense.

### 7. Managing Your Environment with `uv`

We needed extra Python packages like `streamlit` for the visualizer. To avoid conflicts with other projects, we used a virtual environment.

-   **The Tool:** We used `uv` to create a dedicated virtual environment inside our algorithm's folder (`Algorithms/Simulated_Annealing/.venv/`).
-   **The Process:**
    1.  We defined all our dependencies in a `pyproject.toml` file.
    2.  We ran `uv pip install .` to install everything into our virtual environment.
-   **Key Learning:** Virtual environments are essential for keeping projects isolated and ensuring they have the correct dependencies. `uv` is a fast and modern tool for managing them.
