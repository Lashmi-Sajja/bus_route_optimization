import json
from ortools.constraint_solver import pywrapcp

def print_solution(data, manager, routing, solution):
    """Enhanced solution processor with KPIs and data export for visualization."""
    
    print("\nSolution Found!\n")
    
    # Initialize metrics
    total_time = 0
    total_load = 0
    routes_data = []
    bus_utilization = []
    
    # Get list of used vehicles first to create consistent numbering
    used_vehicles = []
    for vehicle_id in range(data['num_vehicles']):
        if routing.IsVehicleUsed(solution, vehicle_id):
            used_vehicles.append(vehicle_id)
    
    # Create mapping from actual vehicle_id to display_id (0,1,2,3,4,5)
    vehicle_id_mapping = {actual_id: display_id for display_id, actual_id in enumerate(used_vehicles)}
    
    # Process each vehicle route
    for vehicle_id in range(data['num_vehicles']):
        index = routing.Start(vehicle_id)
        route_time = 0
        route_load = 0
        route_stops = []
        stop_aggregation = {}
        
        # Skip if vehicle is not used
        if routing.IsVehicleUsed(solution, vehicle_id):
            
            while not routing.IsEnd(index):
                node_index = manager.IndexToNode(index)
                
                if data['demands'][node_index] > 0:
                    stop_name = data['node_to_stop_name'][node_index]
                    if stop_name not in stop_aggregation:
                        stop_aggregation[stop_name] = 0
                    stop_aggregation[stop_name] += 1
                
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
            if stop_aggregation:
                # Use mapped vehicle ID for display
                display_vehicle_id = vehicle_id_mapping[vehicle_id]
                
                route_info = f"Route for vehicle {display_vehicle_id}:\n Depot -> "
                for stop_name, num_students in stop_aggregation.items():
                    route_info += f"{stop_name} ({num_students} students) -> "
                    route_load += num_students
                    route_stops.append({
                        'stop_name': stop_name,
                        'students': num_students
                    })
                route_info += "Depot"
                route_info += f"\nTotal time of this route: {route_time} min"
                route_info += f"\nTotal load of this route: {route_load}\n"
                
                print(route_info)
                
                # Store route data for analysis with display ID
                routes_data.append({
                    'vehicle_id': display_vehicle_id,  # Use consistent 0-5 numbering
                    'stops': route_stops,
                    'total_time': route_time,
                    'total_load': route_load,
                    'capacity_utilization': (route_load / data['vehicle_capacities'][vehicle_id]) * 100
                })
                
                total_time += route_time
                total_load += route_load
                bus_utilization.append(route_load / data['vehicle_capacities'][vehicle_id] * 100)
    
    # Sort routes by vehicle_id for consistent display
    routes_data.sort(key=lambda x: x['vehicle_id'])
    
    # Calculate and display KPIs
    print(f"\n{'='*50}")
    print("KEY PERFORMANCE INDICATORS")
    print(f"{'='*50}")
    
    active_buses = len(routes_data)
    avg_time_per_student = total_time / total_load if total_load > 0 else 0
    avg_capacity_utilization = sum(bus_utilization) / len(bus_utilization) if bus_utilization else 0
    
    print(f"Total Students Served: {total_load}")
    print(f"Active Buses Used: {active_buses} out of {data['num_vehicles']}")
    print(f"Total Fleet Travel Time: {total_time} minutes ({total_time/60:.1f} hours)")
    print(f"Average Time per Student: {avg_time_per_student:.1f} minutes")
    print(f"Average Bus Capacity Utilization: {avg_capacity_utilization:.1f}%")
    print(f"Objective Value: {solution.ObjectiveValue()}")
    
    # Efficiency metrics
    print(f"\nEFFICIENCY METRICS:")
    print(f"Students per Active Bus: {total_load/active_buses:.1f}")
    print(f"Average Route Time: {total_time/active_buses:.1f} minutes")
    
    # Individual bus utilization
    print(f"\nBUS UTILIZATION BREAKDOWN:")
    bus_capacity = data['vehicle_capacities'][0] if data['vehicle_capacities'] else 50
    for route in routes_data:
        print(f"Bus {route['vehicle_id']}: {route['total_load']}/{bus_capacity} students ({route['capacity_utilization']:.1f}%)")
    
    # Save solution data for HTML map generation
    solution_data = {
        'routes': routes_data,
        'kpis': {
            'total_students': total_load,
            'active_buses': active_buses,
            'total_time': total_time,
            'avg_time_per_student': avg_time_per_student,
            'avg_capacity_utilization': avg_capacity_utilization,
            'objective_value': solution.ObjectiveValue()
        }
    }
    
    # Save to JSON for map visualization
    with open('solution_output.json', 'w') as f:
        json.dump(solution_data, f, indent=2)
    
    print(f"\n✅ Solution data saved to 'solution_output.json' for map visualization")
    
    return solution_data
