"""
Route Generator - Person 3
Generate detailed route sequences from solver output
"""

from solution_formatter import format_solver_output

def generate_routes():
    """Generate routes using Person 1's solver."""
    return format_solver_output()

def validate_routes(solution):
    """Validate route constraints."""
    validation = {"valid": True, "errors": []}
    
    for route in solution["optimized_routes"]:
        stops = route["stops"]
        
        # Check depot constraint
        if stops[0] != "COLLEGE CAMPUS" or stops[-1] != "COLLEGE CAMPUS":
            validation["valid"] = False
            validation["errors"].append(f"{route['route_id']}: Must start/end at COLLEGE CAMPUS")
        
        # Check capacity
        if route["capacity_utilization"] > 1.0:
            validation["valid"] = False
            validation["errors"].append(f"{route['route_id']}: Over capacity")
    
    return validation
