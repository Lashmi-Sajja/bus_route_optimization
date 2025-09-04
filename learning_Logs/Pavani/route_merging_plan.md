# Implementation Plan: Route Merging

## 1. Objective
To implement and refine the core route generation and merging logic for the Clarke & Wright savings algorithm. This plan focuses on establishing the logic for the functions, using robust data classes, and outlining a clear path for testing.

## 2. Key Enhancement: Using Data Classes
The algorithm will be implemented using dedicated data classes for `Stop` and `Route` instead of basic dictionaries.

**Benefits:**
- **Clarity:** Code becomes more readable and self-documenting.
- **Maintainability:** Easier to add features or fix bugs.
- **Robustness:** Enforces a clear structure for the data being passed between functions.

---

## 3. Phase 1: Core Data Structures
These are the primary data structures that the route merging logic will operate on.

```python
import dataclasses

@dataclasses.dataclass
class Stop:
    """Represents a single bus stop with its demand."""
    name: str
    demand: int

@dataclasses.dataclass
class Route:
    """Represents a single bus route."""
    path: list[str]
    demand: int
    distance: float

    def __repr__(self):
        return f"Route(path={self.path}, demand={self.demand}, distance={self.distance:.2f})"

```

---

## 4. Phase 2: Initial Route Generation
This phase creates the starting set of routes, where every stop is served by a dedicated, individual route.

**Logic:**
1.  The function will accept a list of all `Stop` objects and the master distance matrix.
2.  It will iterate through each `Stop` in the list.
3.  For each stop, it will create a simple "out-and-back" path (e.g., `[Depot, Current_Stop, Depot]`).
4.  It will calculate the total travel time for this simple path.
5.  A `Route` object is created containing the path, the stop's demand, and the calculated distance.
6.  The final output is a list containing all of these initial, single-stop routes.

**Implementation:**
```python
def get_route_distance(route_path: list[str], dist_matrix: dict) -> float:
    """Calculates the total distance of a route path."""
    distance = 0
    for i in range(len(route_path) - 1):
        distance += dist_matrix[route_path[i]][route_path[i+1]]
    return float(distance)

def create_initial_routes(stops: list[Stop], dist_matrix: dict, depot_name="Terminus") -> list[Route]:
    """
    Creates one initial route for each stop, starting from the depot and returning.
    """
    routes = []
    for stop in stops:
        route_path = [depot_name, stop.name, depot_name]
        route_distance = get_route_distance(route_path, dist_matrix)
        routes.append(Route(
            path=route_path,
            demand=stop.demand,
            distance=route_distance
        ))
    return routes
```

---

## 5. Phase 3: Route Merging Logic
This is the core of the algorithm. This function attempts to merge two routes based on a potential saving.

**Logic:**
1.  **Identify Routes:** The function receives a `saving` link (e.g., between `stop_i` and `stop_j`). It begins by finding the two separate routes that currently serve `stop_i` and `stop_j`.
2.  **Perform Validation Checks:** Before a merge can occur, a series of critical checks must pass. If any check fails, the merge is aborted, and the routes remain unchanged.
    -   **Check 1 (Different Routes):** The stops `i` and `j` must not already belong to the same route.
    -   **Check 2 (Capacity):** The combined demand of both routes cannot exceed the bus's maximum capacity.
    -   **Check 3 (Endpoints):** This is the key rule of the algorithm. A merge is only valid if one stop is the *last* customer on its route (e.g., `Depot -> ... -> i -> Depot`) and the other stop is the *first* customer on its route (e.g., `Depot -> j -> ... -> Depot`).
3.  **Execute Merge:** If all checks pass, the function proceeds with the merge.
    -   The new, combined path is constructed by linking the two routes (e.g., `Depot -> ... -> i -> j -> ... -> Depot`).
    -   The demand and distance of the new route are calculated.
4.  **Update Route List:**
    -   The two old, separate routes are removed from the master list of routes.
    -   The new, merged route is added to the list.

**Implementation:**
```python
def merge_routes(routes: list[Route], saving: dict, dist_matrix: dict, capacity: int) -> list[Route]:
    """
    Attempts to merge two routes based on a saving, with validation.
    """
    stop_i_name = saving['from']
    stop_j_name = saving['to']

    route_i = next((r for r in routes if stop_i_name in r.path), None)
    route_j = next((r for r in routes if stop_j_name in r.path), None)

    if route_i is None or route_j is None or route_i is route_j:
        return routes

    if route_i.demand + route_j.demand > capacity:
        return routes

    # Check endpoint conditions for merging i -> j or j -> i
    if route_i.path[-2] == stop_i_name and route_j.path[1] == stop_j_name:
        new_path = route_i.path[:-1] + route_j.path[1:]
    elif route_j.path[-2] == stop_j_name and route_i.path[1] == stop_i_name:
        new_path = route_j.path[:-1] + route_i.path[1:]
    else:
        return routes # Not valid endpoints

    # Create new merged route and update the list
    new_demand = route_i.demand + route_j.demand
    new_distance = get_route_distance(new_path, dist_matrix)
    merged_route = Route(path=new_path, demand=new_demand, distance=new_distance)

    routes.remove(route_i)
    routes.remove(route_j)
    routes.append(merged_route)
    
    return routes
```

---

## 6. Phase 4: Testing
To ensure the merging logic is robust, a dedicated test file should be created (`learning_Logs/Pavani/tests/test_route_merging.py`).

**Recommended Test Cases:**
- **Success Case:** A test where two valid routes are successfully merged.
- **Failure Case (Capacity):** A test where merging should fail because the combined demand exceeds bus capacity.
- **Failure Case (Endpoints):** A test where merging should fail because one of the stops is not a valid endpoint of its route.
- **Failure Case (Same Route):** A test where merging should fail because both stops are already in the same route.
