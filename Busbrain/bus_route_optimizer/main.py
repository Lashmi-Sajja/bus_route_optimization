import os
from data_loader import load_data
from demand_transformer import transform_demand
from routing_model_builder import create_routing_model
from constraints import add_capacity_constraint, add_bus_usage_constraint
from solver import solve_vrp
from solution_processor import print_solution
from baseline_solver import create_baseline_solution, print_baseline_solution
from create_visualization import create_html_visualization

def main(data_file_path):
    """Main function to run the bus route optimization with before/after comparison."""
    # 1. Load Data
    base_data = load_data(data_file_path)

    # 2. Transform Demand
    data = transform_demand(base_data)

    # 3. Create and show baseline solution
    baseline_data = create_baseline_solution(data)
    print_baseline_solution(baseline_data)

    # 4. Create Routing Model
    manager, routing = create_routing_model(data)

    # 5. Add Constraints
    add_capacity_constraint(routing, data, manager)
    add_bus_usage_constraint(routing, data)

    # 6. Solve the VRP
    solution = solve_vrp(routing, manager)

    # 7. Print Optimized Solution and Comparison
    if solution:
        print("\n" + "="*60)
        print("OPTIMIZED SOLUTION (After OR-Tools Optimization)")
        print("="*60)
        
        optimized_data = print_solution(data, manager, routing, solution)
        print_comparison(baseline_data, optimized_data)
        
        # 8. Create HTML Visualization
        html_file = create_html_visualization(baseline_data, optimized_data)
        print(f"\n🌐 Open {html_file} in your browser to see the visual comparison!")
        
    else:
        print('No solution found!')

def print_comparison(baseline, optimized):
    """Print before/after comparison."""
    print("\n" + "="*60)
    print("OPTIMIZATION IMPACT COMPARISON")
    print("="*60)
    
    b_kpis = baseline['kpis']
    o_kpis = optimized['kpis']
    
    print(f"{'Metric':<30} {'Before':<15} {'After':<15} {'Improvement':<15}")
    print("-" * 75)
    
    print(f"{'Students Served':<30} {b_kpis['total_students']:<15} {o_kpis['total_students']:<15} {'Same':<15}")
    
    bus_reduction = b_kpis['active_buses'] - o_kpis['active_buses']
    bus_improvement = f"-{bus_reduction} buses" if bus_reduction > 0 else "Same"
    print(f"{'Buses Used':<30} {b_kpis['active_buses']:<15} {o_kpis['active_buses']:<15} {bus_improvement:<15}")
    
    time_reduction = b_kpis['total_time'] - o_kpis['total_time']
    time_improvement = f"-{time_reduction} min" if time_reduction > 0 else f"+{abs(time_reduction)} min"
    print(f"{'Total Time (min)':<30} {b_kpis['total_time']:<15} {o_kpis['total_time']:<15} {time_improvement:<15}")
    
    util_improvement = o_kpis['avg_capacity_utilization'] - b_kpis['avg_capacity_utilization']
    util_change = f"+{util_improvement:.1f}%" if util_improvement > 0 else f"{util_improvement:.1f}%"
    print(f"{'Avg Capacity Util (%)':<30} {b_kpis['avg_capacity_utilization']:.1f}%{'':<10} {o_kpis['avg_capacity_utilization']:.1f}%{'':<10} {util_change:<15}")
    
    print("\n✅ Optimization Complete - See improvements above!")

if __name__ == '__main__':
    # Use complete network with all 588 students from CSV
    json_file_path = '/home/admin-cse/Desktop/Wings_Projects/routers_avanti/bus_optimisation/complete_588_network.json'
    main(json_file_path)
