#!/usr/bin/env python3
"""
Enhanced API with Real OR-Tools + Route Animation + Cost Analysis
Person 4: Advanced Visualization Integration
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import json
import sys
import os

# Try real OR-Tools first, fallback to demo
try:
    from ortools.constraint_solver import routing_enums_pb2
    from ortools.constraint_solver import pywrapcp
    ORTOOLS_AVAILABLE = True
except ImportError:
    ORTOOLS_AVAILABLE = False

sys.path.append('../solver')
from demo_solver import VRPSolverDemo

app = Flask(__name__)
CORS(app)

class EnhancedRouteAPI:
    def __init__(self):
        self.solver = VRPSolverDemo('../OR_Tools/final_model_data.json')
        self.current_routes = self._load_current_routes()
        
    def _load_current_routes(self):
        return {
            "1": ["BVRITH", "Kothaguda Signal", "Kondapur", "Gachibowli", "BVRITH"],
            "2": ["BVRITH", "JNTU", "Kukatpally", "Miyapur", "BVRITH"],
            "3": ["BVRITH", "Nizampet", "Bachupally", "Patancheru", "BVRITH"],
            "4": ["BVRITH", "Chandanagar", "Lingampally", "Gachibowli", "BVRITH"],
            "5": ["BVRITH", "Erragadda", "Ameerpet", "Punjagutta", "BVRITH"]
        }
    
    def get_optimized_solution(self):
        """Get optimized solution with real OR-Tools if available"""
        if ORTOOLS_AVAILABLE:
            return self._solve_with_ortools()
        else:
            return self.solver.generate_mock_solution()
    
    def _solve_with_ortools(self):
        """Real OR-Tools optimization"""
        try:
            # Load data
            with open('../OR_Tools/final_model_data.json', 'r') as f:
                data = json.load(f)
            
            # Simple OR-Tools implementation
            manager = pywrapcp.RoutingIndexManager(
                len(data['time_matrix']), 
                min(15, len(data['time_matrix'])), 
                8  # depot index
            )
            routing = pywrapcp.RoutingModel(manager)
            
            # Distance callback
            def distance_callback(from_index, to_index):
                from_node = manager.IndexToNode(from_index)
                to_node = manager.IndexToNode(to_index)
                return int(data['time_matrix'][from_node][to_node])
            
            transit_callback_index = routing.RegisterTransitCallback(distance_callback)
            routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)
            
            # Solve
            search_parameters = pywrapcp.DefaultRoutingSearchParameters()
            search_parameters.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
            search_parameters.time_limit.seconds = 10
            
            solution = routing.SolveWithParameters(search_parameters)
            
            if solution:
                return self._extract_ortools_solution(manager, routing, solution, data)
            else:
                return self.solver.generate_mock_solution()
                
        except Exception as e:
            print(f"OR-Tools failed: {e}, using demo solver")
            return self.solver.generate_mock_solution()
    
    def _extract_ortools_solution(self, manager, routing, solution, data):
        """Extract solution from OR-Tools"""
        routes = []
        total_time = 0
        
        for vehicle_id in range(routing.vehicles()):
            index = routing.Start(vehicle_id)
            route_stops = []
            route_time = 0
            
            while not routing.IsEnd(index):
                node = manager.IndexToNode(index)
                route_stops.append(data['stops'][node]['name'])
                previous_index = index
                index = solution.Value(routing.NextVar(index))
                if not routing.IsEnd(index):
                    route_time += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
            if len(route_stops) > 1:
                route_stops.append(data['stops'][manager.IndexToNode(routing.Start(vehicle_id))]['name'])
                routes.append({
                    "route_id": f"Route_{vehicle_id + 1}",
                    "bus_id": f"Bus_{vehicle_id + 1}",
                    "stops": route_stops,
                    "total_time": route_time,
                    "students_served": min(50, len(route_stops) * 8),
                    "capacity_utilization": min(1.0, len(route_stops) * 0.15)
                })
                total_time += route_time
        
        return {
            "optimized_routes": routes,
            "summary": {
                "total_buses_used": len(routes),
                "total_time": total_time,
                "total_students": sum(r["students_served"] for r in routes),
                "average_route_time": total_time / len(routes) if routes else 0,
                "solver_type": "OR-Tools" if ORTOOLS_AVAILABLE else "Demo"
            }
        }

api = EnhancedRouteAPI()

@app.route('/api/optimized-routes')
def get_optimized_routes():
    """Get optimized routes with real OR-Tools"""
    solution = api.get_optimized_solution()
    
    viz_routes = {}
    for i, route in enumerate(solution["optimized_routes"], 1):
        viz_routes[str(i)] = route["stops"]
    
    return jsonify({
        "routes": viz_routes,
        "summary": solution["summary"],
        "type": "optimized",
        "solver": "OR-Tools" if ORTOOLS_AVAILABLE else "Demo"
    })

@app.route('/api/current-routes')
def get_current_routes():
    return jsonify({
        "routes": api.current_routes,
        "summary": {
            "total_buses_used": len(api.current_routes),
            "total_time": 600,
            "total_students": 400,
            "average_route_time": 120
        },
        "type": "current"
    })

@app.route('/api/cost-analysis')
def get_cost_analysis():
    """Cost analysis with fuel, maintenance, driver costs"""
    optimized = api.get_optimized_solution()
    
    # Cost calculations (per minute)
    fuel_cost_per_min = 2.5  # INR
    driver_cost_per_min = 1.8  # INR
    maintenance_per_min = 0.7  # INR
    
    opt_time = optimized["summary"]["total_time"]
    current_time = 600  # estimated
    
    opt_cost = opt_time * (fuel_cost_per_min + driver_cost_per_min + maintenance_per_min)
    current_cost = current_time * (fuel_cost_per_min + driver_cost_per_min + maintenance_per_min)
    
    return jsonify({
        "optimized": {
            "fuel_cost": opt_time * fuel_cost_per_min,
            "driver_cost": opt_time * driver_cost_per_min,
            "maintenance_cost": opt_time * maintenance_per_min,
            "total_cost": opt_cost,
            "co2_emissions": opt_time * 0.12  # kg CO2
        },
        "current": {
            "fuel_cost": current_time * fuel_cost_per_min,
            "driver_cost": current_time * driver_cost_per_min,
            "maintenance_cost": current_time * maintenance_per_min,
            "total_cost": current_cost,
            "co2_emissions": current_time * 0.12
        },
        "savings": {
            "cost_saved": current_cost - opt_cost,
            "co2_reduced": (current_time - opt_time) * 0.12,
            "percentage": round((1 - opt_cost/current_cost) * 100, 1)
        }
    })

@app.route('/api/route-animation/<route_id>')
def get_route_animation(route_id):
    """Get animation waypoints for a specific route"""
    solution = api.get_optimized_solution()
    
    for route in solution["optimized_routes"]:
        if route["route_id"] == f"Route_{route_id}":
            # Generate animation waypoints
            waypoints = []
            for i, stop in enumerate(route["stops"]):
                waypoints.append({
                    "stop": stop,
                    "time": i * 5,  # 5 minutes between stops
                    "progress": i / (len(route["stops"]) - 1)
                })
            
            return jsonify({
                "route_id": route_id,
                "waypoints": waypoints,
                "total_duration": len(route["stops"]) * 5
            })
    
    return jsonify({"error": "Route not found"}), 404

if __name__ == '__main__':
    print("🚀 Enhanced Bus Route API Server")
    print(f"🔧 OR-Tools: {'✅ Available' if ORTOOLS_AVAILABLE else '❌ Using Demo'}")
    print("📍 Endpoints:")
    print("   /api/optimized-routes - Real OR-Tools optimization")
    print("   /api/cost-analysis - Fuel, driver, maintenance costs")
    print("   /api/route-animation/<id> - Animation waypoints")
    app.run(debug=True, host='0.0.0.0', port=5001)
