"""
Visualization module for bus route optimization results.
Creates interactive maps and charts showing optimized routes.
"""

import folium
from folium import plugins
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import random
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class RouteVisualizer:
    """Create visualizations for optimized bus routes."""
    
    def __init__(self, solution: Dict, output_dir: str = "output"):
        """
        Initialize visualizer with solution data.
        
        Args:
            solution: Solution dictionary from optimizer
            output_dir: Directory to save visualization files
        """
        self.solution = solution
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Color palette for different routes
        self.colors = [
            '#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7',
            '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9'
        ]
    
    def create_route_map(self, filename: str = "route_map.html") -> str:
        """
        Create interactive map showing all bus routes.
        
        Args:
            filename: Name of the output HTML file
            
        Returns:
            Path to the saved HTML file
        """
        output_path = self.output_dir / filename
        
        # Get route coordinates
        routes_data = self._get_routes_with_coords()
        
        if not routes_data:
            logger.warning("No route data available for mapping")
            return str(output_path)
        
        # Calculate map center
        all_coords = []
        for route in routes_data:
            for coord in route['coordinates']:
                all_coords.append([coord['lat'], coord['lng']])
        
        if not all_coords:
            center_lat, center_lng = 17.4065, 78.4772  # Default to Hyderabad
        else:
            center_lat = np.mean([coord[0] for coord in all_coords])
            center_lng = np.mean([coord[1] for coord in all_coords])
        
        # Create base map
        m = folium.Map(
            location=[center_lat, center_lng],
            zoom_start=12,
            tiles='OpenStreetMap'
        )
        
        # Add depot marker
        folium.Marker(
            [center_lat, center_lng],
            popup="Bus Depot",
            tooltip="Starting Point",
            icon=folium.Icon(color='red', icon='home', prefix='fa')
        ).add_to(m)
        
        # Add routes
        for i, route in enumerate(routes_data):
            color = self.colors[i % len(self.colors)]
            
            # Create route polyline
            route_coords = [[coord['lat'], coord['lng']] for coord in route['coordinates']]
            
            # Add depot to start of route
            full_route = [[center_lat, center_lng]] + route_coords
            
            folium.PolyLine(
                full_route,
                color=color,
                weight=4,
                opacity=0.8,
                popup=f"Route: {route['bus_id']}<br>Students: {route['total_students']}<br>Utilization: {route['utilization']:.1%}"
            ).add_to(m)
            
            # Add stop markers
            for j, stop in enumerate(route['coordinates']):
                folium.CircleMarker(
                    [stop['lat'], stop['lng']],
                    radius=8 + (stop['students'] / 3),  # Size based on student count
                    popup=f"""
                    <b>{stop['name']}</b><br>
                    Stop ID: {stop['stop_id']}<br>
                    Students: {stop['students']}<br>
                    Bus: {route['bus_id']}<br>
                    Sequence: {j+1}
                    """,
                    tooltip=f"{stop['name']} ({stop['students']} students)",
                    color='black',
                    weight=2,
                    fillColor=color,
                    fillOpacity=0.7
                ).add_to(m)
                
                # Add sequence number
                folium.Marker(
                    [stop['lat'], stop['lng']],
                    icon=folium.DivIcon(
                        html=f"<div style='font-size: 12px; color: white; font-weight: bold;'>{j+1}</div>",
                        icon_size=(20, 20),
                        icon_anchor=(10, 10)
                    )
                ).add_to(m)
        
        # Add legend
        legend_html = self._create_map_legend(routes_data)
        m.get_root().html.add_child(folium.Element(legend_html))
        
        # Add plugins for better interaction
        plugins.MeasureControl().add_to(m)
        plugins.Fullscreen().add_to(m)
        
        # Save map
        m.save(str(output_path))
        logger.info(f"Route map saved to {output_path}")
        return str(output_path)
    
    def create_utilization_chart(self, filename: str = "utilization_chart.html") -> str:
        """
        Create bar chart showing bus utilization.
        
        Args:
            filename: Name of the output HTML file
            
        Returns:
            Path to the saved HTML file
        """
        output_path = self.output_dir / filename
        
        # Prepare data
        active_routes = [r for r in self.solution['routes'] if r['stops']]
        
        if not active_routes:
            logger.warning("No active routes to visualize")
            return str(output_path)
        
        bus_ids = [route['bus_id'] for route in active_routes]
        utilizations = [route['utilization'] * 100 for route in active_routes]
        students = [route['total_students'] for route in active_routes]
        capacities = [route['capacity'] for route in active_routes]
        
        # Create bar chart
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=bus_ids,
            y=utilizations,
            text=[f"{util:.1f}%<br>{students[i]}/{capacities[i]}" 
                  for i, util in enumerate(utilizations)],
            textposition='auto',
            marker_color=px.colors.qualitative.Set3,
            hovertemplate="<b>%{x}</b><br>" +
                         "Utilization: %{y:.1f}%<br>" +
                         "Students: %{customdata[0]}<br>" +
                         "Capacity: %{customdata[1]}<extra></extra>",
            customdata=list(zip(students, capacities))
        ))
        
        # Add target line
        fig.add_hline(
            y=80, 
            line_dash="dash", 
            line_color="red",
            annotation_text="Target: 80%"
        )
        
        fig.update_layout(
            title="Bus Utilization by Route",
            xaxis_title="Bus ID",
            yaxis_title="Utilization (%)",
            yaxis=dict(range=[0, 100]),
            template="plotly_white",
            height=500
        )
        
        fig.write_html(str(output_path))
        logger.info(f"Utilization chart saved to {output_path}")
        return str(output_path)
    
    def create_performance_dashboard(self, filename: str = "dashboard.html") -> str:
        """
        Create comprehensive performance dashboard.
        
        Args:
            filename: Name of the output HTML file
            
        Returns:
            Path to the saved HTML file
        """
        output_path = self.output_dir / filename
        
        active_routes = [r for r in self.solution['routes'] if r['stops']]
        
        if not active_routes:
            logger.warning("No data for dashboard")
            return str(output_path)
        
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Bus Utilization', 'Travel Time Distribution', 
                          'Students per Route', 'Summary Statistics'),
            specs=[[{"type": "bar"}, {"type": "histogram"}],
                   [{"type": "bar"}, {"type": "table"}]]
        )
        
        bus_ids = [route['bus_id'] for route in active_routes]
        utilizations = [route['utilization'] * 100 for route in active_routes]
        travel_times = [route['total_time'] for route in active_routes]
        student_counts = [route['total_students'] for route in active_routes]
        
        # Utilization bar chart
        fig.add_trace(
            go.Bar(x=bus_ids, y=utilizations, name="Utilization %",
                  marker_color='lightblue'),
            row=1, col=1
        )
        
        # Travel time histogram
        fig.add_trace(
            go.Histogram(x=travel_times, nbinsx=10, name="Travel Time",
                        marker_color='lightgreen'),
            row=1, col=2
        )
        
        # Students per route
        fig.add_trace(
            go.Bar(x=bus_ids, y=student_counts, name="Students",
                  marker_color='orange'),
            row=2, col=1
        )
        
        # Summary table
        summary = self.solution['summary']
        fig.add_trace(
            go.Table(
                header=dict(values=['Metric', 'Value'],
                          fill_color='paleturquoise',
                          align='left'),
                cells=dict(values=[
                    ['Total Buses Used', 'Total Students', 'Avg Utilization', 
                     'Total Travel Time', 'Routes Count'],
                    [f"{summary['total_buses_used']}", 
                     f"{summary['total_students']}", 
                     f"{summary['average_utilization']:.1%}",
                     f"{summary['total_travel_time']:.1f} min",
                     f"{len(active_routes)}"]
                ],
                fill_color='lavender',
                align='left')
            ),
            row=2, col=2
        )
        
        fig.update_layout(
            title_text="Bus Route Optimization Dashboard",
            showlegend=False,
            height=800,
            template="plotly_white"
        )
        
        fig.write_html(str(output_path))
        logger.info(f"Performance dashboard saved to {output_path}")
        return str(output_path)
    
    def create_static_summary_plot(self, filename: str = "summary_plot.png") -> str:
        """
        Create static matplotlib summary plot.
        
        Args:
            filename: Name of the output PNG file
            
        Returns:
            Path to the saved PNG file
        """
        output_path = self.output_dir / filename
        
        active_routes = [r for r in self.solution['routes'] if r['stops']]
        
        if not active_routes:
            logger.warning("No data for static plot")
            return str(output_path)
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Bus Route Optimization Summary', fontsize=16, fontweight='bold')
        
        bus_ids = [route['bus_id'] for route in active_routes]
        utilizations = [route['utilization'] * 100 for route in active_routes]
        travel_times = [route['total_time'] for route in active_routes]
        student_counts = [route['total_students'] for route in active_routes]
        
        # Utilization bar chart
        bars1 = ax1.bar(bus_ids, utilizations, color='skyblue', alpha=0.7)
        ax1.axhline(y=80, color='red', linestyle='--', label='Target (80%)')
        ax1.set_title('Bus Utilization')
        ax1.set_ylabel('Utilization (%)')
        ax1.tick_params(axis='x', rotation=45)
        ax1.legend()
        
        # Add value labels on bars
        for bar, util in zip(bars1, utilizations):
            ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 1,
                    f'{util:.1f}%', ha='center', va='bottom')
        
        # Travel time histogram
        ax2.hist(travel_times, bins=min(10, len(travel_times)), color='lightgreen', alpha=0.7)
        ax2.set_title('Travel Time Distribution')
        ax2.set_xlabel('Travel Time (minutes)')
        ax2.set_ylabel('Number of Routes')
        
        # Students per route
        bars3 = ax3.bar(bus_ids, student_counts, color='orange', alpha=0.7)
        ax3.set_title('Students per Route')
        ax3.set_ylabel('Number of Students')
        ax3.tick_params(axis='x', rotation=45)
        
        # Add value labels
        for bar, count in zip(bars3, student_counts):
            ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                    str(count), ha='center', va='bottom')
        
        # Summary statistics
        summary = self.solution['summary']
        stats_text = f"""
        Total Buses Used: {summary['total_buses_used']}
        Total Students: {summary['total_students']}
        Average Utilization: {summary['average_utilization']:.1%}
        Total Travel Time: {summary['total_travel_time']:.1f} min
        
        Performance Metrics:
        • Routes with >80% utilization: {len([r for r in active_routes if r['utilization'] > 0.8])}
        • Average route time: {np.mean(travel_times):.1f} min
        • Max utilization: {max(utilizations):.1f}%
        • Min utilization: {min(utilizations):.1f}%
        """
        
        ax4.text(0.1, 0.9, stats_text, transform=ax4.transAxes, fontsize=10,
                verticalalignment='top', fontfamily='monospace')
        ax4.set_xlim(0, 1)
        ax4.set_ylim(0, 1)
        ax4.axis('off')
        ax4.set_title('Summary Statistics')
        
        plt.tight_layout()
        plt.savefig(str(output_path), dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Summary plot saved to {output_path}")
        return str(output_path)
    
    def _get_routes_with_coords(self) -> List[Dict]:
        """Extract routes with coordinate information."""
        routes_with_coords = []
        
        for route in self.solution['routes']:
            if not route['stops']:
                continue
                
            route_data = {
                'bus_id': route['bus_id'],
                'total_students': route['total_students'],
                'utilization': route['utilization'],
                'coordinates': []
            }
            
            for stop in route['stops']:
                route_data['coordinates'].append({
                    'lat': stop['latitude'],
                    'lng': stop['longitude'],
                    'name': stop['stop_name'],
                    'students': stop['students'],
                    'stop_id': stop['stop_id']
                })
            
            routes_with_coords.append(route_data)
        
        return routes_with_coords
    
    def _create_map_legend(self, routes_data: List[Dict]) -> str:
        """Create HTML legend for the map."""
        legend_html = """
        <div style='position: fixed; 
                    bottom: 50px; left: 50px; width: 200px; height: auto; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:14px; padding: 10px;
                    '>
        <h4>Bus Routes Legend</h4>
        """
        
        for i, route in enumerate(routes_data):
            color = self.colors[i % len(self.colors)]
            legend_html += f"""
            <div style='margin: 5px 0;'>
                <span style='color: {color}; font-size: 18px;'>●</span>
                <b>{route['bus_id']}</b><br>
                <small>Students: {route['total_students']} | 
                Utilization: {route['utilization']:.1%}</small>
            </div>
            """
        
        legend_html += """
        <div style='margin-top: 10px; font-size: 12px;'>
            <span style='color: red;'>🏠</span> Depot<br>
            <span style='font-size: 14px;'>●</span> Stops (size ∝ students)
        </div>
        </div>
        """
        
        return legend_html
    
    def generate_all_visualizations(self) -> Dict[str, str]:
        """
        Generate all visualization types.
        
        Returns:
            Dictionary mapping visualization names to file paths
        """
        visualizations = {}
        
        try:
            visualizations['map'] = self.create_route_map()
            visualizations['utilization'] = self.create_utilization_chart()
            visualizations['dashboard'] = self.create_performance_dashboard()
            visualizations['summary_plot'] = self.create_static_summary_plot()
            
            logger.info("All visualizations generated successfully")
            return visualizations
            
        except Exception as e:
            logger.error(f"Error generating visualizations: {e}")
            raise


def main():
    """Test the visualization module with sample data."""
    # Sample solution data
    sample_solution = {
        'routes': [
            {
                'bus_id': 'BUS_001',
                'capacity': 40,
                'stops': [
                    {
                        'stop_id': 'STOP_001',
                        'stop_name': 'School Gate',
                        'students': 15,
                        'arrival_time': 10.5,
                        'latitude': 17.4065,
                        'longitude': 78.4772
                    },
                    {
                        'stop_id': 'STOP_002',
                        'stop_name': 'Market Square',
                        'students': 12,
                        'arrival_time': 20.3,
                        'latitude': 17.4165,
                        'longitude': 78.4872
                    }
                ],
                'total_students': 27,
                'total_time': 35.5,
                'utilization': 0.675
            },
            {
                'bus_id': 'BUS_002',
                'capacity': 45,
                'stops': [
                    {
                        'stop_id': 'STOP_003',
                        'stop_name': 'City Center',
                        'students': 20,
                        'arrival_time': 15.0,
                        'latitude': 17.3965,
                        'longitude': 78.4672
                    }
                ],
                'total_students': 20,
                'total_time': 25.0,
                'utilization': 0.444
            }
        ],
        'summary': {
            'total_buses_used': 2,
            'total_students': 47,
            'total_travel_time': 60.5,
            'average_utilization': 0.56
        }
    }
    
    # Create visualizer and generate all outputs
    visualizer = RouteVisualizer(sample_solution)
    outputs = visualizer.generate_all_visualizations()
    
    print("Generated visualizations:")
    for vis_type, path in outputs.items():
        print(f"  {vis_type}: {path}")


if __name__ == "__main__":
    main()