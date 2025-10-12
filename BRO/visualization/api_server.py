#!/usr/bin/env python3
"""
API Server for Bus Route Optimization Visualization
Person 4: Visualization Integration
"""

from flask import Flask, jsonify
from flask_cors import CORS
import sys
import os

sys.path.append('../solver')
from demo_solver import VRPSolverDemo

app = Flask(__name__)
CORS(app)

# Initialize solver
solver = VRPSolverDemo('../OR_Tools/final_model_data.json')

# Current hardcoded routes for comparison
CURRENT_ROUTES = {
    "1": ["BVRITH", "Kothaguda Signal", "Kondapur", "Gachibowli", "BVRITH"],
    "2": ["BVRITH", "JNTU", "Kukatpally", "Miyapur", "BVRITH"],
    "3": ["BVRITH", "Nizampet", "Bachupally", "Patancheru", "BVRITH"],
    "4": ["BVRITH", "Chandanagar", "Lingampally", "Gachibowli", "BVRITH"],
    "5": ["BVRITH", "Erragadda", "Ameerpet", "Punjagutta", "BVRITH"]
}

@app.route('/api/optimized-routes')
def get_optimized_routes():
    """Get optimized routes from solver"""
    solution = solver.generate_mock_solution()
    
    # Convert to simple format for visualization
    viz_routes = {}
    for i, route in enumerate(solution["optimized_routes"], 1):
        viz_routes[str(i)] = route["stops"]
    
    return jsonify({
        "routes": viz_routes,
        "summary": solution["summary"],
        "type": "optimized"
    })

@app.route('/api/current-routes')
def get_current_routes():
    """Get current hardcoded routes for comparison"""
    return jsonify({
        "routes": CURRENT_ROUTES,
        "summary": {
            "total_buses_used": len(CURRENT_ROUTES),
            "total_time": 600,
            "total_students": 400,
            "average_route_time": 120
        },
        "type": "current"
    })

@app.route('/api/comparison')
def get_comparison():
    """Get comparison data"""
    optimized = get_optimized_routes().get_json()
    current = get_current_routes().get_json()
    
    return jsonify({
        "current": current,
        "optimized": optimized,
        "improvements": {
            "time_saved": current["summary"]["total_time"] - optimized["summary"]["total_time"],
            "buses_saved": current["summary"]["total_buses_used"] - optimized["summary"]["total_buses_used"],
            "efficiency_gain": round((1 - optimized["summary"]["total_time"] / current["summary"]["total_time"]) * 100, 1)
        }
    })

if __name__ == '__main__':
    print("🚀 Starting Bus Route API Server...")
    print("📍 http://localhost:5000/api/optimized-routes")
    print("📍 http://localhost:5000/api/current-routes") 
    print("📍 http://localhost:5000/api/comparison")
    app.run(debug=True, host='0.0.0.0', port=5000)
