def create_baseline_solution(data):
    """Create a simple baseline solution using nearest neighbor approach."""
    
    # Get bus capacity from data
    bus_capacity = data.get('vehicle_capacities', [50])[0] if 'vehicle_capacities' in data else 50
    
    # Simple greedy assignment: fill buses sequentially starting from bus 0
    routes = []
    current_bus = 0
    current_load = 0
    current_route = []
    
    # Skip depot (index 0)
    for i in range(1, len(data['demands'])):
        if data['demands'][i] > 0:
            stop_name = data['node_to_stop_name'][i]
            students = data['demands'][i]
            
            # If adding this student would exceed capacity, start new bus
            if current_load + students > bus_capacity:
                if current_route:
                    routes.append({
                        'vehicle_id': current_bus,
                        'stops': current_route,
                        'total_load': current_load
                    })
                current_bus += 1
                current_route = []
                current_load = 0
            
            current_route.append({
                'stop_name': stop_name,
                'students': students
            })
            current_load += students
    
    # Add final route
    if current_route:
        routes.append({
            'vehicle_id': current_bus,
            'stops': current_route,
            'total_load': current_load
        })
    
    # Calculate baseline metrics
    total_students = sum(route['total_load'] for route in routes)
    buses_used = len(routes)
    avg_utilization = sum(route['total_load']/bus_capacity*100 for route in routes) / buses_used if buses_used > 0 else 0
    
    # Estimate travel time more realistically
    total_stops = sum(len(route['stops']) for route in routes)
    estimated_time = total_stops * 45 + buses_used * 120
    
    baseline_data = {
        'routes': routes,
        'kpis': {
            'total_students': total_students,
            'active_buses': buses_used,
            'total_time': estimated_time,
            'avg_capacity_utilization': avg_utilization,
            'avg_time_per_student': estimated_time / total_students if total_students > 0 else 0
        }
    }
    
    return baseline_data

def print_baseline_solution(baseline_data):
    """Print the baseline solution for comparison."""
    print("\n" + "="*60)
    print("BASELINE SOLUTION (Before Optimization)")
    print("="*60)
    
    for route in baseline_data['routes']:
        print(f"\nRoute for vehicle {route['vehicle_id']}:")
        print(" Depot -> ", end="")
        for stop in route['stops']:
            print(f"{stop['stop_name']} ({stop['students']} students) -> ", end="")
        print("Depot")
        print(f"Total load: {route['total_load']}")
    
    kpis = baseline_data['kpis']
    print(f"\nBASELINE KPIs:")
    print(f"Total Students Served: {kpis['total_students']}")
    print(f"Buses Used: {kpis['active_buses']}")
    print(f"Estimated Total Time: {kpis['total_time']} minutes ({kpis['total_time']/60:.1f} hours)")
    print(f"Average Capacity Utilization: {kpis['avg_capacity_utilization']:.1f}%")
    print(f"Average Time per Student: {kpis['avg_time_per_student']:.1f} minutes")
