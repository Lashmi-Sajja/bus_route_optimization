import pandas as pd

def load_data():
    """Loads all student and route data from the excel files and calculates demand."""
    # Load all student data
    students_df_first_year = pd.read_excel("First year.xlsx")
    students_df_second_year = pd.read_excel("Second year.xlsx")
    students_df_third_year = pd.read_excel("Third year.xlsx")
    students_df_fourth_year = pd.read_excel("Fourth year.xlsx")

    # Combine all student dataframes
    all_students_df = pd.concat([
        students_df_first_year,
        students_df_second_year,
        students_df_third_year,
        students_df_fourth_year
    ], ignore_index=True)

    # Load all route data
    route_6_df = pd.read_excel("Route_6.xlsx")
    route_13_df = pd.read_excel("Route_13.xlsx")
    route_8_df = pd.read_excel("Route_8.xlsx")
    route_10_df = pd.read_excel("Route_10.xlsx")

    # Combine all unique stops from all routes
    all_stops_df = pd.concat([route_6_df, route_13_df, route_8_df, route_10_df], ignore_index=True).drop_duplicates(subset=["Stop Name"])

    # Calculate demand at each stop
    # Normalize stop names for merging
    all_students_df["Halt_Normalized"] = all_students_df["Halt"].str.lower().str.strip()
    all_stops_df["Stop Name_Normalized"] = all_stops_df["Stop Name"].str.lower().str.strip()

    demand_at_halts = all_students_df.groupby("Halt_Normalized").size().reset_index(name="Demand")

    # Merge demand with all stops data
    routes_with_demand_df = pd.merge(all_stops_df, demand_at_halts, left_on="Stop Name_Normalized", right_on="Halt_Normalized", how="left")
    routes_with_demand_df["Demand"] = routes_with_demand_df["Demand"].fillna(0).astype(int)

    # --- IMPORTANT: Acknowledge limitation in demand calculation due to inconsistent stop names ---
    # The current demand calculation relies on exact matches (after basic normalization) between
    # student 'Halt' names and route 'Stop Name' names. This might lead to undercounting demand
    # for stops where the names are semantically similar but not identical. A more robust solution
    # would require manual mapping, fuzzy matching, or external geographical data.
    # -------------------------------------------------------------------------------------------

    return all_students_df, routes_with_demand_df, route_6_df, route_13_df, route_8_df, route_10_df

def calculate_travel_time_matrix(routes_df, route_6_df, route_13_df, route_8_df, route_10_df):
    """Calculates the travel time matrix between stops based on adjacent travel times.

    Assumes the 'Time' column is cumulative time from the depot.
    """
    def time_to_minutes(time_str):
        h, m = map(int, time_str.split(':'))
        return h * 60 + m

    # Convert 'Time' to minutes from midnight for easier calculation
    route_6_df["Time_min"] = route_6_df["Time"].apply(time_to_minutes)
    route_13_df["Time_min"] = route_13_df["Time"].apply(time_to_minutes)
    route_8_df["Time_min"] = route_8_df["Time"].apply(time_to_minutes)
    route_10_df["Time_min"] = route_10_df["Time"].apply(time_to_minutes)

    adjacent_travel_times = {}
    depot_time_min = time_to_minutes("07:20") # Assuming a start time for the bus from depot

    # Process Route 6
    stops_6 = route_6_df["Stop Name"].tolist()
    times_6 = route_6_df["Time_min"].tolist()
    adjacent_travel_times[("Depot", stops_6[0])] = times_6[0] - depot_time_min
    for i in range(len(stops_6) - 1):
        time_diff = times_6[i+1] - times_6[i]
        adjacent_travel_times[(stops_6[i], stops_6[i+1])] = time_diff

    # Process Route 13
    stops_13 = route_13_df["Stop Name"].tolist()
    times_13 = route_13_df["Time_min"].tolist()
    adjacent_travel_times[("Depot", stops_13[0])] = times_13[0] - depot_time_min
    for i in range(len(stops_13) - 1):
        time_diff = times_13[i+1] - times_13[i]
        adjacent_travel_times[(stops_13[i], stops_13[i+1])] = time_diff

    # Process Route 8
    stops_8 = route_8_df["Stop Name"].tolist()
    times_8 = route_8_df["Time_min"].tolist()
    adjacent_travel_times[("Depot", stops_8[0])] = times_8[0] - depot_time_min
    for i in range(len(stops_8) - 1):
        time_diff = times_8[i+1] - times_8[i]
        adjacent_travel_times[(stops_8[i], stops_8[i+1])] = time_diff

    # Process Route 10
    stops_10 = route_10_df["Stop Name"].tolist()
    times_10 = route_10_df["Time_min"].tolist()
    adjacent_travel_times[("Depot", stops_10[0])] = times_10[0] - depot_time_min
    for i in range(len(stops_10) - 1):
        time_diff = times_10[i+1] - times_10[i]
        adjacent_travel_times[(stops_10[i], stops_10[i+1])] = time_diff

    # Build a full travel time matrix using Floyd-Warshall (or similar shortest path algorithm)
    all_nodes = ["Depot"] + routes_df["Stop Name"].tolist()
    time_matrix = pd.DataFrame(float('inf'), index=all_nodes, columns=all_nodes)
    for node in all_nodes:
        time_matrix.loc[node, node] = 0

    # Populate with adjacent travel times (and their reverse for symmetric travel)
    for (start, end), time in adjacent_travel_times.items():
        time_matrix.loc[start, end] = time
        time_matrix.loc[end, start] = time # Add reverse path

    # Floyd-Warshall algorithm
    for k in all_nodes:
        for i in all_nodes:
            for j in all_nodes:
                time_matrix.loc[i, j] = min(time_matrix.loc[i, j], time_matrix.loc[i, k] + time_matrix.loc[k, j])

    return time_matrix

class ClarkWright:
    def __init__(self, routes_df, travel_time_matrix, bus_capacity):
        self.routes_df = routes_df
        self.travel_time_matrix = travel_time_matrix
        self.bus_capacity = bus_capacity
        self.stops = routes_df["Stop Name"].tolist()
        self.depot = "Depot"

        # Initial routes: Each stop is served by a dedicated bus from the depot
        # Represent routes as lists of stops, excluding the depot at ends
        self.current_routes = [[stop] for stop in self.stops]
        
        # Map stop name to its demand
        self.stop_demands = {row["Stop Name"]: row["Demand"] for index, row in routes_df.iterrows()}

    def calculate_savings(self):
        """Calculates the savings for merging any two routes."""
        savings = []
        for i in range(len(self.stops)):
            for j in range(i + 1, len(self.stops)):
                stop_i = self.stops[i]
                stop_j = self.stops[j]

                # s(i, j) = time(Depot, i) + time(Depot, j) - time(i, j)
                # Assuming time(Depot, i) is travel_time_matrix.loc["Depot", stop_i]
                # and time(i, j) is travel_time_matrix.loc[stop_i, stop_j]
                try:
                    s_ij = self.travel_time_matrix.loc[self.depot, stop_i] + \
                           self.travel_time_matrix.loc[self.depot, stop_j] - \
                           self.travel_time_matrix.loc[stop_i, stop_j]
                    savings.append((s_ij, stop_i, stop_j))
                except KeyError: # Handle cases where a stop might not be in the matrix (e.g., Depot not connected to all)
                    continue
        # Sort savings in descending order
        savings.sort(key=lambda x: x[0], reverse=True)
        return savings

    def get_route_for_stop(self, stop):
        """Finds the route that a given stop belongs to."""
        for route in self.current_routes:
            if stop in route:
                return route
        return None

    def get_route_demand(self, route):
        """Calculates the total demand for a given route."""
        total_demand = 0
        for stop in route:
            total_demand += self.stop_demands.get(stop, 0)
        return total_demand

    def is_endpoint(self, route, stop):
        """Checks if a stop is an endpoint of a route."""
        return route[0] == stop or route[-1] == stop

    def can_merge_routes(self, route1, route2, stop_i, stop_j):
        """Checks if two routes can be merged based on capacity and adjacency."""
        # 1. Routes must be different
        if route1 == route2:
            print(f"  Cannot merge: Same route. Route1: {route1}, Route2: {route2}")
            return False

        # 2. Check if stop_i and stop_j are endpoints of their respective routes
        if not (self.is_endpoint(route1, stop_i) and self.is_endpoint(route2, stop_j)):
            print(f"  Cannot merge: Stops are not endpoints. Stop_i: {stop_i} in {route1}, Stop_j: {stop_j} in {route2}")
            return False

        # 3. Check if stop_i and stop_j are directly connected (not through depot)
        if self.travel_time_matrix.loc[stop_i, stop_j] == float('inf'):
            print(f"  Cannot merge: Stops {stop_i} and {stop_j} are not directly connected.")
            return False

        # 4. Check capacity constraint
        merged_demand = self.get_route_demand(route1) + self.get_route_demand(route2)
        if merged_demand > self.bus_capacity:
            print(f"  Cannot merge: Capacity exceeded. Merged demand: {merged_demand}, Capacity: {self.bus_capacity}")
            return False

        return True

    def merge_routes(self, route1, route2, stop_i, stop_j):
        """Merges two routes and updates the current_routes list."""
        # Remove old routes
        self.current_routes.remove(route1)
        self.current_routes.remove(route2)

        new_route = []

        # Determine how to concatenate based on which ends are being merged
        # The goal is to connect stop_i and stop_j.

        # Case 1: route1 ends with stop_i, route2 starts with stop_j
        if route1[-1] == stop_i and route2[0] == stop_j:
            new_route = route1 + route2
        # Case 2: route1 starts with stop_i, route2 ends with stop_j
        elif route1[0] == stop_i and route2[-1] == stop_j:
            new_route = route2 + route1
        # Case 3: route1 ends with stop_i, route2 ends with stop_j (reverse route2)
        elif route1[-1] == stop_i and route2[-1] == stop_j:
            new_route = route1 + route2[::-1]
        # Case 4: route1 starts with stop_i, route2 starts with stop_j (reverse route1)
        elif route1[0] == stop_i and route2[0] == stop_j:
            new_route = route1[::-1] + route2
        else:
            raise ValueError("Invalid merge points for routes.")

        self.current_routes.append(new_route)

    def optimize_routes(self):
        """Applies the Clark-Wright algorithm to optimize bus routes."""
        savings = self.calculate_savings()

        for s_ij, stop_i, stop_j in savings:
            route1 = self.get_route_for_stop(stop_i)
            route2 = self.get_route_for_stop(stop_j)

            # Only attempt to merge if stops are in different routes
            if route1 is route2:
                print(f"  Skipping merge: {stop_i} and {stop_j} are already in the same route.")
                continue

            print(f"\nAttempting to merge {stop_i} and {stop_j}")
            print(f"Route1: {route1}, Route2: {route2}")
            if route1 and route2 and self.can_merge_routes(route1, route2, stop_i, stop_j):
                print(f"Merging {stop_i} and {stop_j}")
                self.merge_routes(route1, route2, stop_i, stop_j)
                print(f"Current routes after merge: {self.current_routes}")

        return self.current_routes

if __name__ == "__main__":
    all_students_df, routes_with_demand_df, route_6_df, route_13_df, route_8_df, route_10_df = load_data()
    print("All Students data (first 5 rows):\n", all_students_df.head())
    print("\nRoutes with Demand (first 5 rows):\n", routes_with_demand_df.head())

    travel_time_matrix = calculate_travel_time_matrix(routes_with_demand_df, route_6_df, route_13_df, route_8_df, route_10_df)
    print("\nTravel Time Matrix (first 5x5 rows):\n", travel_time_matrix.iloc[:5, :5])

    # Initialize ClarkWright algorithm
    # Assuming a bus capacity for now, this needs to be dynamic or user-defined
    BUS_CAPACITY = 50 # Example capacity
    clark_wright = ClarkWright(routes_with_demand_df, travel_time_matrix, BUS_CAPACITY)

    # Calculate and print savings
    savings = clark_wright.calculate_savings()
    print("\nTop 5 Savings:")
    for s, i, j in savings[:5]:
        print(f"Saving: {s:.2f}, Stops: {i} and {j}")

    # Optimize routes (currently a placeholder)
    optimized_routes = clark_wright.optimize_routes()
    print("\nOptimized Routes:")
    for i, route in enumerate(optimized_routes):
        # Add depot to the beginning and end for printing
        full_route = [clark_wright.depot] + route + [clark_wright.depot]
        print(f"Route {i+1}: {full_route} (Demand: {clark_wright.get_route_demand(route)})")