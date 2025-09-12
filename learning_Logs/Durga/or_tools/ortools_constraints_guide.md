# How Google OR-Tools Handles Constraints

This document explains the fundamental approach Google OR-Tools uses to solve complex routing problems. It's different from a step-by-step algorithm like Clarke & Wright.

## The Declarative Approach: Stating the Rules

Instead of writing code that tells the program *how* to build a route (e.g., "find the biggest saving, merge the routes, check capacity"), with OR-Tools you simply **declare the rules (constraints)** of the problem and **define your goals (objectives)**.

The solver then uses powerful, general-purpose search algorithms to explore all possible solutions and find the best one that doesn't break any of your rules.

## Core Concept: Dimensions

The key to handling constraints that accumulate along a route (like travel time, weight, or number of students) is using **Dimensions**. You can think of a dimension as a counter that you set up for each vehicle.

You register a dimension (e.g., 'Time' or 'Capacity') with the routing model, and the solver automatically keeps track of its value as it builds routes.

## Handling Simple Constraints: Bus Capacity

This is a classic use of a dimension.

1.  **Define Demand:** Each stop is given a "demand" (e.g., the number of students to be picked up).
2.  **Create Capacity Dimension:** You add a 'Capacity' dimension to the model.
3.  **Set Vehicle Capacity:** You tell the dimension the maximum capacity for each bus.

Now, when the solver explores possibilities, it automatically discards any partial route where the cumulative demand of the stops exceeds the vehicle's capacity. It's not something you have to check in a loop; it's a fundamental rule of the search.

## Handling Complex Constraints

This is where OR-Tools excels.

1.  **Time Windows:**
    This works just like capacity but uses a 'Time' dimension.
    -   **Step 1: Create Time Dimension** - You add a 'Time' dimension based on your travel time matrix.
    -   **Step 2: Set Time Windows** - For each stop, you provide the earliest and latest allowed arrival time (e.g., `(480, 510)` minutes from the start of the day).
    The solver will only consider solutions where the cumulative travel time to a stop falls within that stop's specific window.

2.  **Route Fairness (Minimizing the Longest Route):**
    This is a multi-objective problem: you want to minimize total travel time AND minimize the maximum (longest) route.
    -   **Step 1: Use the Time Dimension** - This reuses the same 'Time' dimension from the time window constraint.
    -   **Step 2: Set a Global Span Cost** - You can tell the solver to penalize solutions that are imbalanced. By setting a "global span cost", you add a high penalty to the solution's score if there's a large difference between the shortest and longest route. This forces the solver to find more equitable routes, even if it means the *total* fleet time is slightly higher.

3.  **Split Deliveries (Serving One Stop with Multiple Buses):**
    OR-Tools can handle this with a clever data modeling trick that Trupti documented.
    -   **Step 1: The "Passenger Unit" Transformation** - Instead of telling the solver a stop has a demand of 30, you tell it there are 30 individual "passengers" at that location, each with a demand of 1.
    -   **Step 2: Solver Freedom** - The solver is now free to assign these 30 individual units to different vehicles. It might assign 20 to Bus A and 10 to Bus B. When you parse the solution, you simply count how many units from that location were assigned to each bus to get the final student count.