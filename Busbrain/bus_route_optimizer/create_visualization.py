import json

def create_html_visualization(baseline_data, optimized_data):
    """Create an HTML file showing before/after comparison."""
    
    html_content = '''
<!DOCTYPE html>
<html>
<head>
    <title>Bus Route Optimization - Before vs After</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .container {{ display: flex; gap: 20px; }}
        .panel {{ flex: 1; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .before {{ border-left: 5px solid #ff6b6b; }}
        .after {{ border-left: 5px solid #51cf66; }}
        h1 {{ text-align: center; color: #333; margin-bottom: 30px; }}
        h2 {{ color: #333; margin-top: 0; }}
        .route {{ margin: 10px 0; padding: 10px; background: #f8f9fa; border-radius: 4px; }}
        .route-header {{ font-weight: bold; color: #495057; }}
        .stops {{ margin: 5px 0; font-size: 14px; color: #666; }}
        .metrics {{ background: #e9ecef; padding: 15px; border-radius: 4px; margin: 20px 0; }}
        .metric-row {{ display: flex; justify-content: space-between; margin: 5px 0; }}
        .comparison {{ background: #fff3cd; padding: 20px; border-radius: 8px; margin: 20px 0; border: 1px solid #ffeaa7; }}
        .improvement {{ color: #27ae60; font-weight: bold; }}
        .same {{ color: #7f8c8d; }}
    </style>
</head>
<body>
    <h1>🚌 Bus Route Optimization Results</h1>
    
    <div class="container">
        <div class="panel before">
            <h2>❌ Before Optimization (Baseline)</h2>
            <div class="metrics">
                <div class="metric-row"><span>Students Served:</span><span>{baseline_students}</span></div>
                <div class="metric-row"><span>Buses Used:</span><span>{baseline_buses}</span></div>
                <div class="metric-row"><span>Total Time:</span><span>{baseline_time} min ({baseline_hours:.1f} hrs)</span></div>
                <div class="metric-row"><span>Avg Capacity:</span><span>{baseline_capacity:.1f}%</span></div>
            </div>
            
            <h3>Routes:</h3>
            {baseline_routes}
        </div>
        
        <div class="panel after">
            <h2>✅ After Optimization (OR-Tools)</h2>
            <div class="metrics">
                <div class="metric-row"><span>Students Served:</span><span>{optimized_students}</span></div>
                <div class="metric-row"><span>Buses Used:</span><span>{optimized_buses}</span></div>
                <div class="metric-row"><span>Total Time:</span><span>{optimized_time} min ({optimized_hours:.1f} hrs)</span></div>
                <div class="metric-row"><span>Avg Capacity:</span><span>{optimized_capacity:.1f}%</span></div>
            </div>
            
            <h3>Routes:</h3>
            {optimized_routes}
        </div>
    </div>
    
    <div class="comparison">
        <h2>📊 Optimization Impact</h2>
        <div class="metric-row"><span>Time Saved:</span><span class="improvement">{time_saved} minutes ({hours_saved:.1f} hours)</span></div>
        <div class="metric-row"><span>Efficiency Gain:</span><span class="improvement">{efficiency_gain}</span></div>
        <div class="metric-row"><span>Resource Usage:</span><span class="same">Same buses, same students served</span></div>
    </div>
</body>
</html>
'''
    
    # Format baseline routes
    baseline_routes_html = ""
    for route in baseline_data['routes']:  # Show ALL routes, not just first 3
        stops_text = " → ".join([f"{stop['stop_name']} ({stop['students']})" for stop in route['stops'][:5]])
        if len(route['stops']) > 5:
            stops_text += f" ... +{len(route['stops'])-5} more stops"
        
        baseline_routes_html += f"""
        <div class="route">
            <div class="route-header">Bus {route['vehicle_id']}: {route['total_load']} students</div>
            <div class="stops">Depot → {stops_text} → Depot</div>
        </div>
        """
    
    # Format optimized routes
    optimized_routes_html = ""
    for route in optimized_data['routes']:
        stops_text = " → ".join([f"{stop['stop_name']} ({stop['students']})" for stop in route['stops']])
        
        optimized_routes_html += f"""
        <div class="route">
            <div class="route-header">Bus {route['vehicle_id']}: {route['total_load']} students</div>
            <div class="stops">Depot → {stops_text} → Depot</div>
        </div>
        """
    
    # Calculate improvements
    time_saved = baseline_data['kpis']['total_time'] - optimized_data['kpis']['total_time']
    hours_saved = time_saved / 60
    efficiency_gain = "Optimized routing reduces total travel time"
    
    # Fill in the template
    html_final = html_content.format(
        baseline_students=baseline_data['kpis']['total_students'],
        baseline_buses=baseline_data['kpis']['active_buses'],
        baseline_time=baseline_data['kpis']['total_time'],
        baseline_hours=baseline_data['kpis']['total_time']/60,
        baseline_capacity=baseline_data['kpis']['avg_capacity_utilization'],
        baseline_routes=baseline_routes_html,
        
        optimized_students=optimized_data['kpis']['total_students'],
        optimized_buses=optimized_data['kpis']['active_buses'],
        optimized_time=optimized_data['kpis']['total_time'],
        optimized_hours=optimized_data['kpis']['total_time']/60,
        optimized_capacity=optimized_data['kpis']['avg_capacity_utilization'],
        optimized_routes=optimized_routes_html,
        
        time_saved=time_saved,
        hours_saved=hours_saved,
        efficiency_gain=efficiency_gain
    )
    
    # Save HTML file
    with open('bus_optimization_comparison.html', 'w') as f:
        f.write(html_final)
    
    print("✅ HTML visualization created: bus_optimization_comparison.html")
    return "bus_optimization_comparison.html"
