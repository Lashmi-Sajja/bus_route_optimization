import streamlit as st
import numpy as np
import networkx as nx
import random
import matplotlib.pyplot as plt
import pandas as pd

# --- Cute & Fun App Title and Description ---
st.set_page_config(
    page_title="🚌 Bus Route Optimizer (Genetic Algorithm)",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🌟 The Bus Route Optimizing Super-Generator! 🌟")
st.markdown("Hey there! Welcome to the visual debugger for your bus route optimization. This little tool helps you see how a **Genetic Algorithm** works its magic to find the best bus routes. Click the button and watch the bus routes evolve right before your eyes!")

# --- 1. Data Generation (Our Playground) ---
def create_random_data():
    """Generates synthetic data for the bus route problem."""
    stops = {
        'Depot': (0, 0, 0),  # x, y, student_count
        'Stop_A': (10, 5, 5),
        'Stop_B': (15, 12, 8),
        'Stop_C': (-5, 10, 3),
        'Stop_D': (-10, -8, 6),
        'Stop_E': (20, -5, 2),
        'Stop_F': (-12, 15, 7),
        'Stop_G': (5, -15, 9),
        'Stop_H': (-20, 0, 4),
        'Stop_I': (25, 1, 1),
        'Stop_J': (-2, 22, 10),
        'Stop_K': (18, -18, 5)
    }
    
    stop_names = list(stops.keys())
    stop_locations = {name: (x, y) for name, (x, y, _) in stops.items()}
    student_counts = {name: students for name, (_, _, students) in stops.items()}

    # Calculate distance matrix (Euclidean distance)
    dist_matrix = pd.DataFrame(index=stop_names, columns=stop_names, dtype=float)
    for i in stop_names:
        for j in stop_names:
            x1, y1 = stop_locations[i]
            x2, y2 = stop_locations[j]
            dist_matrix.loc[i, j] = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)

    return stops, dist_matrix, stop_locations, student_counts

# --- 2. Genetic Algorithm Core Functions ---
class Chromosome:
    """Represents a single solution (a set of bus routes)."""
    def __init__(self, routes):
        self.routes = routes
        self.fitness = 0.0
        self.travel_time = 0.0
        self.utilization = 0.0

def create_initial_population(num_individuals, stops, bus_capacities):
    """Generates a random initial population of chromosomes."""
    population = []
    available_stops = list(stops.keys())
    available_stops.remove('Depot')
    
    for _ in range(num_individuals):
        routes = [[] for _ in bus_capacities]
        current_capacities = [0] * len(bus_capacities)
        temp_stops = available_stops[:]
        random.shuffle(temp_stops)

        # Distribute stops to buses while respecting capacity
        for stop in temp_stops:
            assigned = False
            shuffled_buses = list(range(len(bus_capacities)))
            random.shuffle(shuffled_buses)
            for i in shuffled_buses:
                if current_capacities[i] + stops[stop][2] <= bus_capacities[i]:
                    routes[i].append(stop)
                    current_capacities[i] += stops[stop][2]
                    assigned = True
                    break
            if not assigned:
                # If a stop cannot be assigned, add to first route (will be penalized)
                routes[0].append(stop)
        
        # Add Depot to start and end of each route (only if route has stops)
        final_routes = []
        for route in routes:
            if route:  # Only add depot if route has stops
                final_routes.append(['Depot'] + route + ['Depot'])
            else:
                final_routes.append([])
        
        population.append(Chromosome(final_routes))
    
    return population

def calculate_fitness(chromosome, dist_matrix, stops, bus_capacities):
    """Calculates the fitness score of a chromosome."""
    total_travel_time = 0
    total_students_on_buses = 0
    penalty = 0
    
    # Check for unassigned stops
    all_assigned_stops = set()
    for route in chromosome.routes:
        all_assigned_stops.update([s for s in route if s != 'Depot'])
    required_stops = set(stops.keys())
    required_stops.remove('Depot')
    if len(all_assigned_stops) != len(required_stops):
        penalty += 1000  # Big penalty for not serving all stops
        
    for i, route in enumerate(chromosome.routes):
        if not route or len(route) <= 2:  # Empty route or just depot-depot
            continue

        # Check capacity constraint
        current_students = sum(stops[stop][2] for stop in route if stop != 'Depot')
        if current_students > bus_capacities[i]:
            penalty += 500  # Penalty for exceeding capacity

        # Calculate travel time
        bus_travel_time = 0
        for j in range(len(route) - 1):
            bus_travel_time += dist_matrix.loc[route[j], route[j+1]]
        
        total_travel_time += bus_travel_time
        total_students_on_buses += current_students
        
    chromosome.travel_time = total_travel_time
    # Utilization is an average for simplicity
    total_capacity = sum(bus_capacities)
    chromosome.utilization = (total_students_on_buses / total_capacity) * 100 if total_capacity > 0 else 0
    
    # Fitness is the inverse of total travel time + penalties
    chromosome.fitness = 1 / (total_travel_time + penalty + 1e-6)

def select_parents(population):
    """Selects two parents using tournament selection."""
    pool = random.sample(population, min(3, len(population))) # Pick 3 random individuals or less
    pool.sort(key=lambda x: x.fitness, reverse=True)
    return pool[0]

def crossover(parent1, parent2, stops_data):
    """Performs crossover to create a child chromosome."""
    child_routes = [route[:] for route in parent1.routes]  # Deep copy
    
    # Simple one-point crossover on the routes list
    crossover_point = random.randint(1, len(parent1.routes) - 1)
    
    child_routes = [route[:] for route in parent1.routes[:crossover_point]] + [route[:] for route in parent2.routes[crossover_point:]]
    
    # Check for duplicate and missing stops
    all_stops = set()
    for route in child_routes:
        all_stops.update([s for s in route if s != 'Depot'])
    
    original_stops = set(stops_data.keys())
    original_stops.remove('Depot')

    # Simple fix for missing/duplicate stops
    for stop in original_stops:
        if stop not in all_stops:
            # Find a non-empty route to add the stop
            non_empty_routes = [i for i, route in enumerate(child_routes) if route]
            if non_empty_routes:
                random_bus_index = random.choice(non_empty_routes)
                insert_pos = random.randint(1, len(child_routes[random_bus_index]) - 1)
                child_routes[random_bus_index].insert(insert_pos, stop)
            else:
                # If no routes exist, create a new one
                child_routes[0] = ['Depot', stop, 'Depot']
    
    return Chromosome(child_routes)

def mutate(chromosome, mutation_rate):
    """Mutates a chromosome by swapping or reassigning stops."""
    if random.random() < mutation_rate:
        # Pick two random stops to swap within the whole plan
        all_stops_in_plan = []
        for route_idx, route in enumerate(chromosome.routes):
            for stop_idx, stop in enumerate(route):
                if stop != 'Depot':
                    all_stops_in_plan.append((route_idx, stop_idx, stop))
        
        if len(all_stops_in_plan) > 1:
            (route1_idx, stop1_idx, stop1) = random.choice(all_stops_in_plan)
            (route2_idx, stop2_idx, stop2) = random.choice(all_stops_in_plan)
            
            # Swap the stops
            chromosome.routes[route1_idx][stop1_idx] = stop2
            chromosome.routes[route2_idx][stop2_idx] = stop1

# --- 3. Streamlit App & Visuals ---
if 'simulation_running' not in st.session_state:
    st.session_state.simulation_running = False

# Sidebar for GA parameters
with st.sidebar:
    st.header("⚙️ Settings")
    st.markdown("Tweak the algorithm's DNA!")
    population_size = st.slider("Population Size", 10, 200, 50)
    generations = st.slider("Generations", 10, 500, 100)
    mutation_rate = st.slider("Mutation Rate", 0.01, 0.5, 0.1, step=0.01)
    
    if st.button("Start the Evolution! 🚀"):
        st.session_state.simulation_running = True

# Prepare data
stops_data, dist_matrix, stop_locations, student_counts = create_random_data()
bus_capacities = [10, 13, 7] # As per user request

# Main content area
if st.session_state.simulation_running:
    
    # Placeholders for dynamic updates
    progress_bar = st.progress(0)
    status_text = st.empty()
    best_info_container = st.empty()
    graph_container = st.empty()

    population = create_initial_population(population_size, stops_data, bus_capacities)

    for i in range(generations):
        # Calculate fitness for all individuals
        for individual in population:
            calculate_fitness(individual, dist_matrix, stops_data, bus_capacities)
        
        # Sort by fitness (best first)
        population.sort(key=lambda x: x.fitness, reverse=True)
        
        best_individual = population[0]
        
        # Update UI
        progress_bar.progress((i + 1) / generations)
        status_text.info(f"🧬 Generation {i+1} of {generations}: Evolving new routes...")

        # Display best solution so far
        with best_info_container.container():
            st.subheader(f"Best Solution So Far: Generation {i+1}")
            st.info(f"✨ Total Travel Time: **{best_individual.travel_time:.2f}** units | Bus Utilization: **{best_individual.utilization:.2f}%**")
            
            # --- Draw the Graph ---
            G = nx.Graph()
            
            # Add nodes
            for name, (x, y) in stop_locations.items():
                G.add_node(name, pos=(x, y))

            # Add edges for each route
            colors = ['red', 'blue', 'green', 'purple', 'orange']
            
            fig, ax = plt.subplots(figsize=(10, 8))
            
            # Draw nodes
            pos = {name: (x, y) for name, (x, y) in stop_locations.items()}
            nx.draw_networkx_nodes(G, pos, node_size=500, node_color='skyblue', ax=ax)
            
            # Draw labels
            labels = {name: f"{name}\n({student_counts[name]})" for name in stop_locations.keys()}
            nx.draw_networkx_labels(G, pos, labels=labels, font_size=8, ax=ax)
            
            # Draw edges for each bus route
            for bus_idx, route in enumerate(best_individual.routes):
                if len(route) > 1:
                    color = colors[bus_idx % len(colors)]
                    for j in range(len(route) - 1):
                        start_pos = pos[route[j]]
                        end_pos = pos[route[j+1]]
                        ax.plot([start_pos[0], end_pos[0]], [start_pos[1], end_pos[1]], 
                               color=color, linewidth=2, alpha=0.7, 
                               label=f'Bus {bus_idx+1}' if j == 0 else "")

            ax.legend()
            plt.title("Visualizing the Best Routes!")
            plt.axis('off')
            graph_container.pyplot(fig)

        # Create new population for the next generation
        new_population = []
        
        # Keep the best individual (elitism)
        new_population.append(best_individual)
        
        # Crossover and mutate to fill the rest of the population
        while len(new_population) < population_size:
            parent1 = select_parents(population)
            parent2 = select_parents(population)
            child = crossover(parent1, parent2, stops_data)
            mutate(child, mutation_rate)
            new_population.append(child)
            
        population = new_population

    st.success("🎉 Evolution Complete! Here is the final, optimized solution.")
    st.balloons()
    
    # Final display
    for bus_idx, route in enumerate(best_individual.routes):
        if route:  # Only show non-empty routes
            st.write(f"**Bus {bus_idx + 1} (Capacity: {bus_capacities[bus_idx]})**: {' → '.join(route)}")

# --- 4. Explanations for the user ---
st.markdown("---")

with st.expander("🤔 So, what's a Genetic Algorithm?"):
    st.markdown("""
        Imagine a bunch of tiny little solutions floating around, like a population of creatures. Some are good at what they do, some are not. A Genetic Algorithm (GA) is a fancy name for a process that mimics **biological evolution** to solve a problem!

        * **🧬 Chromosomes:** Each "creature" is a single solution to our problem. In our case, a chromosome is a complete set of bus routes for all the buses.
        * **💪 Fitness:** We give each creature a "fitness score." The better the solution (e.g., lower travel time, all stops served), the higher its score! The fittest solutions are most likely to survive.
        * **❤️ Crossover:** Two fit parent solutions "mate" and combine parts of their "DNA" (their routes) to create a new, hopefully even better child solution.
        * **🌀 Mutation:** Sometimes, a small, random change happens in a child's "DNA." For us, this might be swapping two stops on a route. This helps the algorithm explore new possibilities!
        
        Over many generations, the population gets better and better, leading to a super-fit, optimal solution!
    """)

with st.expander("💡 How does this help with my bus problem?"):
    st.markdown("""
        Your bus routing problem is a super tough puzzle known as **CVRPTW**. It's so complex that trying to check every single possible route would take forever (like, a gazillion years!). That's where GAs shine!

        * **Smart Search:** Instead of brute-forcing, the GA cleverly searches for good solutions by evolving them, just like nature.
        * **Handles Rules:** We build all your rules (bus capacity, all stops served) directly into the "fitness score." If a solution breaks a rule, it gets a massive penalty, so the algorithm learns to avoid it.
        * **Multiple Goals:** We can tell the algorithm to care about multiple things at once, like minimizing travel time *and* balancing bus workloads. The GA will find a solution that's a great compromise!
        * **Finds the 'Near-Perfect' Solution:** While it might not find the *absolute* perfect route, it's really good at finding a "near-perfect" one in a reasonable amount of time. That's a huge win for a problem this big!
    """)
