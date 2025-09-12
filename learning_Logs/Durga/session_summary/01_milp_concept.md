# What is MILP?

MILP stands for **Mixed-Integer Linear Programming**.

It is a mathematical method used to find the best possible solution to a problem given a set of rules. It's a powerful way to handle complex optimization scenarios.

### Breakdown of the Term

*   **Linear Programming (LP):** This means the problem's goal (the "objective") and its rules (the "constraints") are all expressed as simple, linear equations. For example, `Cost = 5x + 3y` is a linear equation. The goal is to find the values of `x` and `y` that make the `Cost` as low as possible.

*   **Mixed-Integer (MI):** This is the crucial part. It means that in addition to continuous variables (which can have any value, like 2.5), some variables are required to be whole numbers ("integers"). This is essential for decisions that are "yes/no" or can't be fractional.

### How it Applies to Our Bus Routing Problem

In our project, we can model the bus routing challenge as an MILP:

*   **Objective:** Minimize the total travel time of all buses. This is a linear sum.
*   **Constraints (Rules):**
    *   A bus cannot carry more students than its capacity (a linear inequality).
    *   Every stop with students must be visited (a logical rule).
*   **Integer Variables:** The most important decisions are integer-based. For example, we can have a variable `is_bus_A_assigned_to_stop_5?`. This variable can only be `1` (yes) or `0` (no). You can't half-assign a bus to a stop. This is what makes it an "Integer" programming problem.

Google OR-Tools is a high-level suite that has powerful, specialized solvers for MILP problems like this one.
