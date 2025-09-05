### Onboarding Guide for the Algorithm Controller (Durga)

This document outlines the key information and files to review to prepare for the role of "Algorithm Controller" for the bus route optimization project.

### 1. Understand the Core Algorithm: Clarke & Wright Savings

Before writing any code, a solid conceptual grasp of the algorithm is essential.

*   **What to read:** `03_Approach.txt`. This file provides a clear, step-by-step explanation of the algorithm:
    1.  **Initial State:** Start with one route per stop (e.g., Terminus -> Stop A -> Terminus).
    2.  **Calculate "Savings":** For any two stops (A and B), the time saved by linking them is calculated with the formula:
        `Saving(A, B) = Time(Terminus, A) + Time(Terminus, B) - Time(A, B)`
    3.  **Rank Savings:** Create a list of all possible savings, sorted from highest to lowest.
    4.  **Merge Routes:** Go through the sorted list and merge the two routes if the stops are valid endpoints and the combined student count does not exceed bus capacity.

### 2. Understand Your Specific Role as the "Orchestrator"

Your job is to be the "conductor" of the orchestra, connecting the work of your teammates.

*   **What to read:** `04_Group_Distribution.txt` and `14_GroupRole_ImplementationPlan.txt`.
*   **Key takeaway:** You will be implementing the "Main Controller" described in Phase 4 of the implementation plan. Your code will call functions written by:
    *   **Trupti (Savings Algorithm Specialist):** Who will provide the `calculate_savings()` function.
    *   **Pavani (Route Merging Engineer):** Who will provide the `merge_routes()` function.

### 3. Master the Key Data and Code Files

This is the most critical part. You need to know exactly what data you're working with and what the existing code does.

*   **What to study:** The file `algorithms/clarke_wright.py`. This file is the heart of the project and contains the functions you will be calling. Read it carefully to understand:
    *   `get_problem_data()`: This function shows how input data is loaded into Python data structures (`demands`, `dist_matrix`). Note the data sources:
        *   `09_students_each_stop.txt` -> `demands` dictionary.
        *   `07_Permutaions_of_Stops.txt` & `08_GraphRepresntation.txt` -> `dist_matrix` dictionary.
    *   `calculate_savings()`: The function Trupti is responsible for. Know that it takes the distance matrix as input and returns a sorted list of savings.
    *   `merge_routes()`: The function Pavani is responsible for. You will call this function inside a loop, passing it the current routes and a specific "saving" to evaluate.
    *   **The `if __name__ == '__main__':` block:** This section at the bottom of the file is your best starting point. It provides a complete, working example of the control flow you need to build.

### Summary: A Concrete Action Plan

To prepare, you should:

1.  **Read `03_Approach.txt`** to get a strong conceptual understanding of the Clarke & Wright algorithm.
2.  **Review `04_Group_Distribution.txt`** to see how your "Controller" role fits in with Trupti's and Pavani's roles.
3.  **Thoroughly study the existing `algorithms/clarke_wright.py` script.** This is your primary source of information. Focus on understanding the main execution block at the bottom, as it's a miniature version of the exact logic you need to implement and manage.
