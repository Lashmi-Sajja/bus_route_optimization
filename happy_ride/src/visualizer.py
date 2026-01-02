import os
import matplotlib.pyplot as plt
import networkx as nx
from typing import Dict, List

class Visualizer:
    """
    Generates visualizations for the optimized bus routes.
    """
    def __init__(self, optimization_data: Dict, optimized_solution: Dict, output_dir="output/route_maps"):
        """
        Initializes the Visualizer.

        Args:
            optimization_data (Dict): The data from the DataProcessor.
            optimized_solution (Dict): The optimized routes from the RouteOptimizer.
            output_dir (str): The directory to save the route maps.
        """
        self.routes = optimized_solution['routes']
        self.students_by_stop = optimization_data['students_by_stop']
        self.stop_mapping = optimization_data['stop_mapping']
        self.output_dir = output_dir
        
        # Create an inverted stop mapping for easy lookup
        self.inv_stop_mapping = {v: k for k, v in self.stop_mapping.items()}

        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def generate_route_maps(self):
        """
        Generates and saves a 'tube map' style visualization for each route.
        """
        print(f"Generating route maps in '{self.output_dir}'...")
        for bus_id, route_info in self.routes.items():
            if not route_info['stops'] or len(route_info['stops']) <= 2: # Skip empty or depot-only routes
                continue
                
            self.generate_single_route_map(bus_id, route_info)

    def generate_single_route_map(self, bus_id: int, route_info: Dict):
        """
        Generates and saves a map for a single bus route.
        """
        G = nx.Graph()
        stops = [self.inv_stop_mapping.get(stop_idx) for stop_idx in route_info['stops']]
        
        # Add nodes with student counts
        node_labels = {}
        for stop_name in stops:
            if stop_name == "COLLEGE CAMPUS":
                student_count = 0
            else:
                student_count = len(self.students_by_stop.get(stop_name, []))
            
            G.add_node(stop_name)
            node_labels[stop_name] = f"{stop_name}\n({student_count} students)"

        # Add edges for the route sequence
        for i in range(len(stops) - 1):
            G.add_edge(stops[i], stops[i+1])

        plt.figure(figsize=(12, 12))
        
        # Use a spring layout for a 'tube map' like appearance
        pos = nx.spring_layout(G, seed=42)
        
        nx.draw(G, pos, with_labels=False, node_color='skyblue', node_size=3000, edge_color='gray', width=2)
        
        # Draw labels separately for better control
        nx.draw_networkx_labels(G, pos, labels=node_labels, font_size=8)

        plt.title(f"Bus {bus_id} Route - {route_info['load']} Students")
        
        # Save the figure
        file_path = os.path.join(self.output_dir, f"bus_{bus_id}_route.png")
        plt.savefig(file_path)
        plt.close()
        
        print(f"   - Saved map for Bus {bus_id} to {file_path}")