"""
Solution processor module for bus routing optimization.
Transforms raw solver solutions into human-readable reports.
"""

import logging
from typing import Dict, List, Any, Optional
from ortools.constraint_solver import routing_enums_pb2
from ortools.constraint_solver import pywrapcp

logger = logging.getLogger(__name__)


def validate_solution(solution) -> bool:
    """Validate that solution object is valid."""
    return solution is not None


def process_and_print_solution(data: Dict[str, Any], manager, routing, solution) -> Dict[str, Any]:
    """
    Process and format the routing solution.
    
    Args:
        data: Dictionary containing problem data
        manager: OR-Tools index manager
        routing: OR-Tools routing model
        solution: OR-Tools solution object
    
    Returns:
        Dictionary containing formatted solution data
    """
    try:
        # Validate solution exists
        if not validate_solution(solution):
            logger.error("No solution found or invalid solution object")
            return {
                "status": "error",
                "message": "No solution found",
                "routes": [],
                "metrics": {}
            }
        
        routes = []
        total_distance = 0
        total_time = 0
        vehicles_used = 0
        
        # Process each vehicle
        for vehicle_id in range(routing.vehicles()):
            index = routing.Start(vehicle_id)
            route_stops = []
            route_students = 0
            route_distance = 0
            route_time = 0
            
            # Check if vehicle is used
            if routing.IsStart(index) and not routing.IsEnd(routing.NextVar(index).Value()):
                vehicles_used += 1
                
                # Traverse the route
                while not routing.IsEnd(index):
                    node_index = manager.IndexToNode(index)
                    route_stops.append(node_index)
                    
                    # Add demand for this stop
                    if 'demands' in data and node_index < len(data['demands']):
                        route_students += data['demands'][node_index]
                    
                    # Get next index
                    previous_index = index
                    index = solution.Value(routing.NextVar(index))
                    
                    # Add distance/time if available
                    if 'distance_matrix' in data:
                        from_node = manager.IndexToNode(previous_index)
                        to_node = manager.IndexToNode(index)
                        if (from_node < len(data['distance_matrix']) and 
                            to_node < len(data['distance_matrix'][from_node])):
                            route_distance += data['distance_matrix'][from_node][to_node]
                
                # Add final stop
                final_node = manager.IndexToNode(index)
                route_stops.append(final_node)
                
                # Create route info
                route_info = {
                    "vehicle_id": vehicle_id,
                    "stops": route_stops,
                    "total_students": route_students,
                    "total_distance": route_distance,
                    "stop_names": []
                }
                
                # Add location names if available
                if 'locations' in data:
                    route_info["stop_names"] = [
                        data['locations'][stop].get('name', f'Stop {stop}') 
                        if stop < len(data['locations']) and isinstance(data['locations'][stop], dict)
                        else f'Stop {stop}'
                        for stop in route_stops
                    ]
                
                routes.append(route_info)
                total_distance += route_distance
                total_time += route_time
                
                # Print route information
                print(f"\nRoute for Vehicle {vehicle_id}:")
                print(f"  Stops: {' -> '.join(map(str, route_stops))}")
                print(f"  Total students: {route_students}")
                print(f"  Total distance: {route_distance:.2f}")
        
        # Calculate metrics
        metrics = {
            "total_vehicles_used": vehicles_used,
            "total_distance": total_distance,
            "total_time": total_time,
            "total_students": sum(route["total_students"] for route in routes)
        }
        
        # Print summary
        print(f"\n=== SOLUTION SUMMARY ===")
        print(f"Vehicles used: {vehicles_used}")
        print(f"Total distance: {total_distance:.2f}")
        print(f"Total students: {metrics['total_students']}")
        
        result = {
            "status": "success",
            "routes": routes,
            "metrics": metrics
        }
        
        logger.info(f"Solution processed successfully: {vehicles_used} vehicles, {len(routes)} routes")
        return result
        
    except Exception as e:
        logger.error(f"Error processing solution: {str(e)}")
        return {
            "status": "error",
            "message": str(e),
            "routes": [],
            "metrics": {}
        }
