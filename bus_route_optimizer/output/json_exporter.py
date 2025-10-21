"""
JSON Exporter - Person 3
Export formatted solutions for visualization and analysis
"""

import json

def export_for_visualization(solution, filename="routes_for_viz.json"):
    """Export routes in format for Person 4's visualization."""
    viz_routes = {}
    
    for i, route in enumerate(solution["optimized_routes"], 1):
        viz_routes[str(i)] = route["stops"]
    
    with open(filename, 'w') as f:
        json.dump(viz_routes, f, indent=2)
    
    return viz_routes

def export_complete_solution(solution, filename="complete_solution.json"):
    """Export complete solution with all details."""
    with open(filename, 'w') as f:
        json.dump(solution, f, indent=2)

def export_summary_csv(solution, filename="route_summary.csv"):
    """Export route summary as CSV."""
    import csv
    
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Route_ID', 'Bus_ID', 'Students', 'Time', 'Utilization', 'Stops_Count'])
        
        for route in solution["optimized_routes"]:
            writer.writerow([
                route["route_id"],
                route["bus_id"], 
                route["students_served"],
                route["total_time"],
                route["capacity_utilization"],
                len(route["stops"])
            ])
