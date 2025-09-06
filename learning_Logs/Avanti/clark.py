# Clarke & Wright Savings Algorithm Implementation
import collections
import heapq

def dijkstra(dist_matrix, start_node):
    """
    Dijkstra's algorithm to find the shortest paths from a single source.
    """
    distances = {node: float('inf') for node in dist_matrix}
    distances[start_node] = 0
    pq = [(0, start_node)]

    while pq:
        current_dist, current_node = heapq.heappop(pq)

        if current_dist > distances[current_node]:
            continue

        for neighbor, weight in dist_matrix[current_node].items():
            distance = current_dist + weight
            if distance < distances[neighbor]:
                distances[neighbor] = distance
                heapq.heappush(pq, (distance, neighbor))
    
    return distances

def get_problem_data():
    """
    This function returns the hardcoded problem data.
    In a real application, this would load data from files or a database.
    """
    # Data from 09_students_each_stop.txt
    demands = {
        "Himayat Nagar": 5,
        "Punjagutta": 6,
        "Ameerpet": 4,
        "SR Nagar": 2,
        "Erragadda": 3,
        "Bharat Nagar": 1,
        "Moosapet": 3,
        "Kphb": 2,
        "jntu": 2,
        "Nizampet": 2,
        "Terminus": 0,
    }

    # All stops excluding the depot
    stops = [stop for stop in demands if stop != "Terminus"]

    # This represents the distance matrix (travel times)
    dist_matrix = collections.defaultdict(dict)
    
    # Initializing matrix for all stops
    all_stops = list(demands.keys())
    for stop1 in all_stops:
        for stop2 in all_stops:
            if stop1 == stop2:
                dist_matrix[stop1][stop2] = 0
            else:
                dist_matrix[stop1][stop2] = float('inf')

    # Raw connections from files
    connections = [
        ("Himayat Nagar", "Punjagutta", 20),
        ("Himayat Nagar", "Ameerpet", 30),
        ("Himayat Nagar", "SR Nagar", 35),
        ("Punjagutta", "Ameerpet", 10),
        ("Punjagutta", "SR Nagar", 15),
        ("Punjagutta", "Erragadda", 22),
        ("Ameerpet", "SR Nagar", 5),
        ("Ameerpet", "Erragadda", 12),
        ("Ameerpet", "Bharat Nagar", 14),
        ("SR Nagar", "Erragadda", 8),
        ("SR Nagar", "Bharat Nagar", 9),
        ("SR Nagar", "Moosapet", 10),
        ("SR Nagar", "Kphb", 13),
        ("Erragadda", "Bharat Nagar", 3),
        ("Erragadda", "Moosapet", 5),
        ("Erragadda", "Kphb", 25),
        ("Bharat Nagar", "Moosapet", 6),
        ("Bharat Nagar", "Kphb", 9),
        ("Bharat Nagar", "jntu", 10),
        ("Moosapet", "Kphb", 8),
        ("Moosapet", "jntu", 20),
        ("Moosapet", "Nizampet", 30),
        ("Kphb", "jntu", 10),
        ("Kphb", "Nizampet", 15),
        ("jntu", "Nizampet", 8),
        ("jntu", "Terminus", 15),
        ("Nizampet", "Terminus", 10),
    ]

    for stop1, stop2, dist in connections:
        dist_matrix[stop1][stop2] = dist
        dist_matrix[stop2][stop1] = dist

    # Floyd-Warshall algorithm to find all-pairs shortest paths
    nodes = list(demands.keys())
    for k in nodes:
        for i in nodes:
            for j in nodes:
                if dist_matrix[i][k] + dist_matrix[k][j] < dist_matrix[i][j]:
                    dist_matrix[i][j] = dist_matrix[i][k] + dist_matrix[k][j]

    return stops, demands, dist_matrix

def get_route_distance(route, dist_matrix):
    """Calculates the total distance of a route."""
    distance = 0
    for i in range(len(route) - 1):
        distance += dist_matrix[route[i]][route[i+1]]
    return distance

def create_initial_routes(stops, demands, dist_matrix, depot_name="Terminus"):
    """Creates one route for each stop, from the depot and back."""
    routes = []
    for stop in stops:
        route = [depot_name, stop, depot_name]
        routes.append({
            'path': route,
            'demand': demands[stop],
            'distance': get_route_distance(route, dist_matrix)
        })
    return routes

def merge_routes(routes, saving, demands, dist_matrix, capacity, depot_name="Terminus"):
    """Attempts to merge two routes based on a saving."""
    stop_i = saving['from']
    stop_j = saving['to']

    route_i, route_j = None, None
    for r in routes:
        if stop_i in r['path']: route_i = r
        if stop_j in r['path']: route_j = r

    # Stops are already in the same route
    if route_i is route_j:
        return routes

    # Check capacity constraint
    if route_i['demand'] + route_j['demand'] > capacity:
        return routes

    # Check if stops are endpoints of their routes (excluding depot)
    path_i = route_i['path']
    path_j = route_j['path']

    # Merge condition: i is the end of a route and j is the start of another
    if path_i[-2] == stop_i and path_j[1] == stop_j:
        new_path = path_i[:-1] + path_j[1:]
        new_demand = route_i['demand'] + route_j['demand']
        new_distance = get_route_distance(new_path, dist_matrix)
        
        # Remove old routes and add the new one
        routes.remove(route_i)
        routes.remove(route_j)
        routes.append({'path': new_path, 'demand': new_demand, 'distance': new_distance})

    # Symmetric case: j is the end of a route and i is the start of another
    elif path_j[-2] == stop_j and path_i[1] == stop_i:
        new_path = path_j[:-1] + path_i[1:]
        new_demand = route_i['demand'] + route_j['demand']
        new_distance = get_route_distance(new_path, dist_matrix)

        routes.remove(route_i)
        routes.remove(route_j)
        routes.append({'path': new_path, 'demand': new_demand, 'distance': new_distance})
        
    return routes

def clarke_wright(bus_capacity):
    """
    Main function to run the Clarke & Wright savings algorithm.
    """
    stops, demands, dist_matrix = get_problem_data()
    depot = "Terminus"

    # Phase 2: Calculate and sort savings
    sorted_savings = calculate_savings(dist_matrix, stops, depot)

    # Phase 3: Create initial routes
    routes = create_initial_routes(stops, demands, dist_matrix, depot)

    # Phase 3: Merge routes based on savings
    for saving in sorted_savings:
        routes = merge_routes(routes, saving, demands, dist_matrix, bus_capacity, depot)
    
    return routes, sorted_savings

def calculate_savings(dist_matrix, stops, depot_name="Terminus"):
    """
    Calculates the savings for all pairs of stops.
    Saving(i, j) = D(depot, i) + D(depot, j) - D(i, j)
    """
    savings = []
    for i in range(len(stops)):
        for j in range(i + 1, len(stops)):
            stop_i = stops[i]
            stop_j = stops[j]
            
            dist_depot_i = dist_matrix[depot_name].get(stop_i, float('inf'))
            dist_depot_j = dist_matrix[depot_name].get(stop_j, float('inf'))
            dist_i_j = dist_matrix[stop_i].get(stop_j, float('inf'))
            
            # Ensure all distances are finite before calculating saving
            if dist_depot_i != float('inf') and dist_depot_j != float('inf') and dist_i_j != float('inf'):
                saving = dist_depot_i + dist_depot_j - dist_i_j
                savings.append({'from': stop_i, 'to': stop_j, 'saving': saving})

    # Sort savings in descending order
    return sorted(savings, key=lambda x: x['saving'], reverse=True)

def validate_and_print_results(routes, all_stops, capacity):
    """Validates the final routes and prints a clear report."""
    print("\n--- Final Route Validation & Summary ---")
    
    if not routes:
        print("No routes were generated.")
        return

    serviced_stops = set()
    total_distance = 0
    
    for i, route in enumerate(routes):
        path = route['path']
        demand = route['demand']
        distance = route['distance']
        total_distance += distance
        
        # Add stops from this path to the serviced set
        for stop in path:
            if stop != "Terminus":
                serviced_stops.add(stop)
        
        # Print route details
        print(f"\nRoute {i+1}:")
        print(f"  Path: {' -> '.join(path)}")
        print(f"  Demand: {demand} students")
        print(f"  Distance: {distance} minutes")
        
        # Validate capacity
        if demand > capacity:
            print(f"  [WARNING] Route demand ({demand}) exceeds bus capacity ({capacity})!")

    # Validate stop coverage
    unserviced_stops = set(all_stops) - serviced_stops
    if unserviced_stops:
        print("\n[ERROR] The following stops were not serviced:")
        for stop in sorted(list(unserviced_stops)):
            print(f"- {stop}")
    else:
        print("\n[SUCCESS] All stops were serviced.")

    # Print summary metrics
    print("\n--- Overall Metrics ---")
    print(f"Total number of buses used: {len(routes)}")
    print(f"Total travel time for all routes: {total_distance} minutes")


if __name__ == '__main__':
    BUS_CAPACITY = 13 
    print(f"Running Clarke-Wright algorithm with bus capacity: {BUS_CAPACITY}")
    
    # Get all stops for validation purposes
    all_stops, _, _ = get_problem_data()
    
    final_routes, _ = clarke_wright(BUS_CAPACITY)
    
    validate_and_print_results(final_routes, all_stops, BUS_CAPACITY)
