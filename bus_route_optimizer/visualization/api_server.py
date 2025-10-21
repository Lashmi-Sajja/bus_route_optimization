#!/usr/bin/env python3
"""
Simple API Server for Bus Optimizer Visualization
"""
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import json
import sys
import os
from pathlib import Path

# Add parent directory to path to import bus_optimizer
sys.path.append(str(Path(__file__).parent.parent))

app = Flask(__name__)
CORS(app)

@app.route('/')
def index():
    """Serve the main visualization page"""
    return send_from_directory('.', 'enhanced_map.html')

@app.route('/enhanced_map.html')
def enhanced_map():
    """Serve the enhanced map"""
    return send_from_directory('.', 'enhanced_map.html')

@app.route('/api/optimized-routes')
def get_optimized_routes():
    """Get optimized routes from bus_optimizer results"""
    try:
        # Check if optimization results exist
        results_path = Path('../optimization_results.json')
        if not results_path.exists():
            # Run optimization if results don't exist
            from bus_optimizer.main import main
            main()
        
        # Load results
        with open(results_path, 'r') as f:
            solution = json.load(f)
        
        # Format for API
        routes = {}
        for i, route in enumerate(solution['routes'], 1):
            route_stops = [stop['stop'] for stop in route['stops']]
            routes[str(i)] = route_stops
        
        return jsonify({
            "routes": routes,
            "summary": {
                "total_buses_used": solution['summary']['total_buses_used'],
                "total_time": solution['summary']['total_time_minutes'],
                "total_students": solution['summary']['total_students_served'],
                "efficiency": solution['summary']['average_capacity_utilization']
            },
            "type": "optimized"
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/current-routes')
def get_current_routes():
    """Get baseline/current routes for comparison"""
    # Simple baseline - fewer buses, less efficient
    current_routes = {
        "1": ["COLLEGE CAMPUS", "LANGAR HOUSE", "LINGAMPALLY X ROADS", "COLLEGE CAMPUS"],
        "2": ["COLLEGE CAMPUS", "PATANCHERU", "BOLLARAM", "COLLEGE CAMPUS"],
        "3": ["COLLEGE CAMPUS", "MIYAPUR", "BACHUPALLY", "COLLEGE CAMPUS"],
        "4": ["COLLEGE CAMPUS", "NIZAMPET", "PRAGATHI NAGAR", "COLLEGE CAMPUS"],
        "5": ["COLLEGE CAMPUS", "KONDAPUR", "GACHIBOWLI", "COLLEGE CAMPUS"]
    }
    
    return jsonify({
        "routes": current_routes,
        "summary": {
            "total_buses_used": 5,
            "total_time": 800,
            "total_students": 250,
            "efficiency": 0.6
        },
        "type": "current"
    })

@app.route('/api/comparison')
def get_comparison():
    """Get comparison between current and optimized routes"""
    try:
        optimized = get_optimized_routes().get_json()
        current = get_current_routes().get_json()
        
        improvements = {
            "time_saved": current['summary']['total_time'] - optimized['summary']['total_time'],
            "buses_difference": optimized['summary']['total_buses_used'] - current['summary']['total_buses_used'],
            "students_difference": optimized['summary']['total_students'] - current['summary']['total_students'],
            "efficiency_gain": (optimized['summary']['efficiency'] - current['summary']['efficiency']) * 100
        }
        
        return jsonify({
            "current": current,
            "optimized": optimized,
            "improvements": improvements
        })
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("🌐 Starting Bus Optimizer API Server...")
    print("📊 Visualization available at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)
