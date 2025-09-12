#!/usr/bin/env python3
"""
This script creates a directed graph from a bus route data.
The nodes of the graph are the bus stops, and the edges are the routes between them.
The weight of each edge is the travel time in minutes.
"""

import networkx as nx
import datetime
import matplotlib.pyplot as plt


def parse_time(time_str: str) -> datetime.datetime:
    """
    Parses a time string in 'h.mm am/pm' or 'h:mm am/pm' format.
    """
    # Replace '.' with ':' for consistent parsing
    time_str = time_str.replace(".", ":")
    return datetime.datetime.strptime(time_str, "%I:%M %p")


def create_route_graph():
    """
    Creates a directed graph from the bus route data.
    """
    # Data from the user
    route_data = [
        {"name": "Sangareddy", "time": "7:30 AM"},
        {"name": "SANGAREDDY X ROAD", "time": "7:35 AM"},
        {"name": "ISNAPUR", "time": "7:45 AM"},
        {"name": "ISNAPUR ROAD", "time": "7:50 AM"},
        {"name": "PATANCHERU", "time": "7:55 AM"},
        {"name": "MUTHANGI", "time": "7:58 AM"},
        {"name": "R C PURAM", "time": "8:00 AM"},
        {"name": "BEERAMGUDA", "time": "8:05 AM"},
        {"name": "ASHOK NAGAR", "time": "8:10 AM"},
        {"name": "JYOTHI THEATRE", "time": "8:12 AM"},
        {"name": "LINGAMPALLY X ROADS", "time": "8:15 AM"},
        {"name": "CHANDANAGAR", "time": "8:20 AM"},
        {"name": "MADINAGUDA", "time": "8:25 AM"},
        {"name": "ALLWYN COLONYROAD", "time": "8:30 AM"},
        {"name": "MIYAPUR", "time": "8:35 AM"},
        {"name": "JP NAGAR", "time": "8:42 AM"},
        {"name": "MIYAPUR BUS DEPOT", "time": "8:45 AM"},
        {"name": "COLLEGE CAMPUS", "time": "9:00 AM"},
    ]

    alternative_route_data = [
        {"name": "BHEL Metro enclave(Beeramguda)", "time": "8:00 AM"},
        {"name": "Navya colony road(Beeramguda)", "time": "8:07 AM"},
        {"name": "Trends(Beeramguda)", "time": "8:10 AM"},
        {"name": "Boskin and Robins(Beeramguda)", "time": "8:17 AM"},
        {"name": "Vijetha (Beeramguda)", "time": "8:18 AM"},
        {"name": "Ratnadeep(Beeramguda)", "time": "8:19 AM"},
        {"name": "Bajaj Electronics(chandanagar)", "time": "8:30 AM"},
        {"name": "GSM Mall(Madinaguda)", "time": "8:35 AM"},
        {"name": "COLLEGE CAMPUS", "time": "9:00 AM"},
    ]

    G = nx.DiGraph()
    all_routes = [route_data, alternative_route_data]

    for route in all_routes:
        for i in range(len(route) - 1):
            stop1 = route[i]
            stop2 = route[i + 1]

            G.add_node(stop1["name"])
            G.add_node(stop2["name"])

            time1 = parse_time(stop1["time"])
            time2 = parse_time(stop2["time"])
            time_diff = (time2 - time1).total_seconds() / 60

            G.add_edge(stop1["name"], stop2["name"], weight=time_diff)

    return G


def visualize_graph(G):
    """
    Visualizes the graph and saves it to a file.
    """
    plt.figure(figsize=(15, 15))
    pos = nx.spring_layout(G, seed=42)
    nx.draw(
        G,
        pos,
        with_labels=True,
        node_size=2500,
        node_color="skyblue",
        font_size=8,
        font_weight="bold",
        arrows=True,
    )
    edge_labels = nx.get_edge_attributes(G, "weight")
    # Format edge labels to 2 decimal places
    edge_labels = {k: f"{v:.2f}" for k, v in edge_labels.items()}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels)
    plt.title("Bus Route Visualization")
    plt.savefig("bus_optimisation/bus_route.png")
    print("\nGraph visualization saved to bus_optimisation/bus_route.png")


if __name__ == "__main__":
    G = create_route_graph()
    print("Graph created successfully!")
    print("\nNodes:")
    for node in G.nodes():
        print(f"- {node}")
    print("\nEdges (source, destination, travel_time_minutes):")
    for edge in G.edges(data=True):
        print(f"- {edge[0]} -> {edge[1]} ({edge[2]['weight']:.2f} mins)")

    # The total time calculation will now be for all routes combined
    total_time = sum(edge[2]["weight"] for edge in G.edges(data=True))
    print(f"\nTotal travel time of all routes: {total_time:.2f} minutes")

    # Find the longest and shortest travel time between two stops
    edge_weights = [edge[2]["weight"] for edge in G.edges(data=True)]
    if edge_weights:
        print(f"Longest travel time between two stops: {max(edge_weights):.2f} minutes")
        print(
            f"Shortest travel time between two stops: {min(edge_weights):.2f} minutes"
        )

    visualize_graph(G)
