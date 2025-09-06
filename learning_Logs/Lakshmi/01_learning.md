# Lakshmi's Learning Log: VRP Strategy Summary

This log summarizes our plan to build a professional-grade routing solution.

### Our Strategy: Adopt OR-Tools for a Robust Solution

- We will implement a new solver based on the **Google OR-Tools** library, following a phased plan from data preparation to model building and solving.
- **Why OR-Tools?** It finds higher-quality solutions than simple heuristics and, most importantly, can handle essential real-world constraints like **Time Windows** and **Split Deliveries**, which our current script cannot. It is also highly scalable.

### Key Insight: Use Directed Graphs for Logical Routes

- **Problem:** A solver may produce a mathematically optimal route that appears illogical (e.g., backtracking).
- **Solution:** This is a data modeling challenge, not a solver flaw. The solution is to create a **directed graph** by providing an asymmetric time matrix, likely using penalties to discourage "backward" paths.
- **Requirement:** This requires us to **manually augment our dataset** with directional information to guide the solver.

### Next Step

- Proceed with implementing the `ortools_solver.py` script as planned.
