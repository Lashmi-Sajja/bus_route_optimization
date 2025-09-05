Study Notes – Google OR-Tools VRP

1.  The Vehicle Routing Problem (VRP) involves finding the most efficient routes for a fleet of vehicles to visit a set of locations. It is a generalization of the Traveling Salesperson Problem (TSP), but for multiple vehicles.

2.  Simply minimizing the *total distance* of all routes isn't ideal, as it often results in using only one vehicle for all stops. A better approach is to minimize the length of the *longest single route* (the "global span"), which is useful when the goal is to complete all deliveries as quickly as possible.

3.  The essential data needed to solve a VRP includes a distance matrix (travel costs between all locations), the number of vehicles in the fleet, and the depot (the starting and ending location for all vehicles).

4.  The main components for solving a VRP with OR-Tools are the `RoutingIndexManager` (to manage indices for locations and vehicles) and the `RoutingModel` (which encapsulates the entire problem).

5.  A "transit callback" is a function you provide to the solver to fetch the travel cost between any two locations from your distance matrix.

6.  "Dimensions" are used to track quantities that accumulate along a vehicle's route, such as travel distance, travel time, or weight of items picked up.

7.  To minimize the longest route, a `Distance` dimension is created, and a high cost is set on its "global span." This forces the solver to prioritize minimizing the maximum route distance among all vehicles.

8.  The `routing.SolveWithParameters()` method is called to find a solution, which can then be inspected to get the route for each vehicle and its total distance.

**VRP Problem Type Comparison**

1.  **Basic VRP (Minimize Max Distance)**
    *   **Primary Goal:** Minimize the length of the longest route.
    *   **Key "Dimension":** `Distance`
    *   **Core Data Needed:** Distance matrix, num vehicles, depot.

2.  **VRP with Capacity Constraints**
    *   **Primary Goal:** Minimize costs while ensuring vehicle capacity is not exceeded.
    *   **Key "Dimension":** `Capacity` (to track load)
    *   **Core Data Needed:** Basic VRP data + vehicle capacities and location demands.

3.  **VRP with Time Windows**
    *   **Primary Goal:** Minimize costs while ensuring each location is visited in its time window.
    *   **Key "Dimension":** `Time` (to track cumulative travel time)
    *   **Core Data Needed:** Basic VRP data + time windows for each location.

**Answers to Next Questions**

1.  **How would we model our "split delivery" requirement using the concepts of demands and dimensions?**

    This is handled with a clever data modeling technique before the data is even given to the solver. It's not a setting you turn on in OR-Tools, but rather a way you structure the problem.

    1.  The "Passenger Unit" Transformation: Instead of thinking of a stop as a single location with a large demand (e.g., "Stop A, Demand: 30"), you transform it into many individual "passengers" at the same location.

    2.  Individual Demands: You would tell the solver there are 30 unique items to pick up at Stop A's location, each with a demand of 1.

    3.  Solver's Freedom: The solver now sees 30 distinct pickup tasks. It is free to assign the first 20 tasks to Bus 1 and the remaining 10 tasks to Bus 2, while still respecting the capacity dimension of each bus (which is just counting these "1-demand" items).

    When you get the solution back, you simply count how many "passengers" from Stop A's location were assigned to each bus to get the final split.

2.  **The page focuses on minimizing the *longest* route via a global span cost. How is this different from, and similar to, minimizing the *total* travel time of all routes combined?**

    They are similar in that both are efficiency goals, but they optimize for different outcomes.

    Similarity:
        Both objectives generally lead to more efficient routes. Reducing the longest route will often reduce the total time, and vice-versa. They are not usually in direct opposition.

    Difference:
        - Minimizing Total Travel Time focuses on fleet cost. The goal is to reduce the sum of all running times, minimizing fuel and operational hours. It doesn't care about fairness; it would accept one bus running for 10 hours and another for 1 hour if the total (11 hours) is the absolute minimum possible.
        - Minimizing the Longest Route (Global Span) focuses on service level and fairness. The goal is to get the last student home as early as possible. It would prefer a solution where two buses both run for 6 hours (longest route is 6 hours) over the 10-hour and 1-hour solution, even though the total travel time is higher (12 hours vs 11 hours).

    Analogy:
        Think of washing 100 dishes with two people. Minimizing total time is like one person washing all 100. Minimizing the longest route is like each person washing 50 so the job is finished in half the time.

3.  **What specific data structures (e.g., lists of lists, dictionaries) do we need to create from our project's data files to serve as the `distance_matrix` and `demands` for the solver?**

    You would need to parse your project's files into these two specific Python data structures:

    `distance_matrix`: This must be a list of lists (a 2D list) of integers or floats.
        - Format: `[[0, 10, 15], [10, 0, 5], [15, 5, 0]]`
        - Structure: `distance_matrix[i][j]` holds the travel time from location i to location j. The indices i and j must be consistent, with the depot usually being index 0. You would read your `time_matrix.csv` and convert it into this exact format.

    `demands`: This must be a simple list of integers.
        - Format: `[0, 1, 1, 1, 1, 1, ...]`
        - Structure: `demands[i]` holds the demand for location i. Crucially, to enable split deliveries, this list would not be `[0, 10, 15, 8]` for the student counts. Instead, you would transform the data so that each of the 10 students from the first stop becomes a 1 in the list, and so on. The list length will equal the total number of "passenger units" plus the depot.