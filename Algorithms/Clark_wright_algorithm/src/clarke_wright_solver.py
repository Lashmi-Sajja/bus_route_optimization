import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt

def load_data(stops_file, times_file):
    """Loads bus stops and travel times from Excel files."""
    bus_stops = pd.read_excel(stops_file)
    travel_times = pd.read_excel(times_file, index_col=0)
    return bus_stops, travel_times

def calculate_savings(travel_times, bus_stops, depot_id):
    """Calculates the savings list."""
    savings = []
    depot_name = bus_stops[bus_stops['StopID'] == depot_id]['StopName'].iloc[0]
    stop_ids = [stop_id for stop_id in bus_stops['StopID'] if stop_id != depot_id]
    
    for i in range(len(stop_ids)):
        for j in range(i + 1, len(stop_ids)):
            stop_i_name = bus_stops[bus_stops['StopID'] == stop_ids[i]]['StopName'].iloc[0]
            stop_j_name = bus_stops[bus_stops['StopID'] == stop_ids[j]]['StopName'].iloc[0]
            s_ij = (travel_times.loc[depot_name, stop_i_name] + 
                    travel_times.loc[depot_name, stop_j_name] - 
                    travel_times.loc[stop_i_name, stop_j_name])
            savings.append({'i': stop_ids[i], 'j': stop_ids[j], 'saving': s_ij})
    return sorted(savings, key=lambda x: x['saving'], reverse=True)

def get_route_for_stop(routes, stop_id):
    """Finds the route that contains a given stop."""
    for route in routes:
        if stop_id in route:
            return route
    return None

def get_route_demand(route, bus_stops):
    """Calculates the total demand for a route."""
    return bus_stops[bus_stops['StopID'].isin(route)]['Students'].sum()

def clarke_wright(bus_stops, travel_times, bus_capacity, depot_id):
    """
    Performs the Clarke-Wright savings algorithm.
    """
    stop_ids = [stop_id for stop_id in bus_stops['StopID'] if stop_id != depot_id]
    routes = [[stop_id] for stop_id in stop_ids]
    
    print("--- Initial Routes ---")
    for route in routes:
        route_stop_names = [bus_stops[bus_stops['StopID'] == stop_id]['StopName'].iloc[0] for stop_id in route]
        print(f"  - Route: {route_stop_names}, Demand: {get_route_demand(route, bus_stops)}")

    savings = calculate_savings(travel_times, bus_stops, depot_id)
    print("\n--- Savings List ---")
    for s in savings:
        print(f"  - Saving: {s['saving']:.2f}, Stops: ({s['i']}, {s['j']})")

    print("\n--- Route Merging Process ---")
    for s in savings:
        i, j = s['i'], s['j']
        route_i = get_route_for_stop(routes, i)
        route_j = get_route_for_stop(routes, j)

        if route_i != route_j:
            is_i_endpoint = (route_i[0] == i or route_i[-1] == i)
            is_j_endpoint = (route_j[0] == j or route_j[-1] == j)

            if is_i_endpoint and is_j_endpoint:
                if get_route_demand(route_i, bus_stops) + get_route_demand(route_j, bus_stops) <= bus_capacity:
                    print(f"\nMerging routes for stops {i} and {j} with saving {s['saving']:.2f}")
                    route_i_names = [bus_stops[bus_stops['StopID'] == stop_id]['StopName'].iloc[0] for stop_id in route_i]
                    route_j_names = [bus_stops[bus_stops['StopID'] == stop_id]['StopName'].iloc[0] for stop_id in route_j]
                    print(f"  - Route i: {route_i_names}, Demand: {get_route_demand(route_i, bus_stops)}")
                    print(f"  - Route j: {route_j_names}, Demand: {get_route_demand(route_j, bus_stops)}")
                    
                    if route_i[-1] == i and route_j[0] == j:
                        new_route = route_i + route_j
                    elif route_i[-1] == i and route_j[-1] == j:
                        new_route = route_i + list(reversed(route_j))
                    elif route_i[0] == i and route_j[0] == j:
                        new_route = list(reversed(route_i)) + route_j
                    elif route_i[0] == i and route_j[-1] == j:
                        new_route = route_j + route_i
                    else:
                        continue

                    routes.remove(route_i)
                    routes.remove(route_j)
                    routes.append(new_route)
                    new_route_names = [bus_stops[bus_stops['StopID'] == stop_id]['StopName'].iloc[0] for stop_id in new_route]
                    print(f"  - New route: {new_route_names}, Demand: {get_route_demand(new_route, bus_stops)}")

    return routes

def calculate_route_cost(route, travel_times, bus_stops, depot_id):
    """Calculates the total travel time for a single route."""
    cost = 0
    depot_name = bus_stops[bus_stops['StopID'] == depot_id]['StopName'].iloc[0]
    current_stop_name = depot_name
    for stop_id in route:
        stop_name = bus_stops[bus_stops['StopID'] == stop_id]['StopName'].iloc[0]
        cost += travel_times.loc[current_stop_name, stop_name]
        current_stop_name = stop_name
    cost += travel_times.loc[current_stop_name, depot_name]
    return cost

def visualize_routes(bus_stops, travel_times, routes, depot_id, title):
    """Visualizes the final optimized bus routes."""
    G = nx.Graph()
    depot_name = bus_stops[bus_stops['StopID'] == depot_id]['StopName'].iloc[0]

    # Add nodes
    for _, stop in bus_stops.iterrows():
        G.add_node(stop['StopName'], label=f"{stop['StopName']}\n({stop['Students']})")

    # Add all possible edges in gray
    for i in bus_stops['StopName']:
        for j in bus_stops['StopName']:
            if i != j:
                G.add_edge(i, j, weight=travel_times.loc[i, j])

    pos = nx.spring_layout(G, seed=42)
    labels = nx.get_node_attributes(G, 'label')
    
    plt.figure(figsize=(15, 15))
    
    nx.draw_networkx_edges(G, pos, edge_color='lightgray', alpha=0.5)
    nx.draw_networkx_nodes(G, pos, node_color='skyblue', node_size=500)
    nx.draw_networkx_labels(G, pos, labels, font_size=8)

    colors = ['red', 'blue', 'green', 'purple', 'orange', 'cyan', 'magenta', 'yellow', 'black']
    for i, route in enumerate(routes):
        route_edges = []
        route_stop_names = [depot_name] + [bus_stops[bus_stops['StopID'] == stop_id]['StopName'].iloc[0] for stop_id in route] + [depot_name]
        for j in range(len(route_stop_names) - 1):
            route_edges.append((route_stop_names[j], route_stop_names[j+1]))
        nx.draw_networkx_edges(G, pos, edgelist=route_edges, edge_color=colors[i % len(colors)], width=2)

    plt.title(title)
    plt.savefig('optimized_routes.png')
    plt.show()

if __name__ == "__main__":
    STOPS_FILE = 'data/bus_stops_combined.xlsx'
    TIMES_FILE = 'data/travel_times_combined.xlsx'
    BUS_CAPACITY = 50

    bus_stops, travel_times = load_data(STOPS_FILE, TIMES_FILE)
    DEPOT_ID = bus_stops[bus_stops['StopName'] == 'Depot']['StopID'].iloc[0]

    optimized_routes = clarke_wright(bus_stops, travel_times, BUS_CAPACITY, DEPOT_ID)

    print("\n--- Final Optimized Routes ---")
    total_cost = 0
    depot_name = bus_stops[bus_stops['StopName'] == 'Depot']['StopName'].iloc[0]
    for i, route in enumerate(optimized_routes):
        cost = calculate_route_cost(route, travel_times, bus_stops, DEPOT_ID)
        total_cost += cost
        route_stop_names = [bus_stops[bus_stops['StopID'] == stop_id]['StopName'].iloc[0] for stop_id in route]
        route_str = ' -> '.join(route_stop_names)
        print(f"Route {i+1}: {depot_name} -> {route_str} -> {depot_name} (Demand: {get_route_demand(route, bus_stops)}, Cost: {cost:.2f})")
    print(f"\nTotal Cost: {total_cost:.2f}")

    visualize_routes(bus_stops, travel_times, optimized_routes, DEPOT_ID, "Optimized Bus Routes")