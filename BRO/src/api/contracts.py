"""
API Contracts for Component Integration
Defines exact data formats between all components
"""

# Solver Input Contract
SOLVER_INPUT_SCHEMA = {
    "stops": ["list of stop names"],
    "time_matrix": "34x34 matrix",
    "fleet": [{"id": "str", "capacity": "int"}],
    "demands": ["list of student counts per stop"]
}

# Solver Output Contract  
SOLVER_OUTPUT_SCHEMA = {
    "optimized_routes": [{
        "route_id": "str",
        "bus_id": "str", 
        "stops": ["list"],
        "total_time": "int",
        "students_served": "int",
        "capacity_utilization": "float"
    }],
    "summary": {
        "total_buses_used": "int",
        "total_students": "int", 
        "average_route_time": "float"
    }
}

# Constraint Validation Contract
CONSTRAINT_REQUIREMENTS = {
    "all_buses_used": True,      # Must use all 15 buses
    "capacity_respected": True,   # No bus > 50 students
    "all_stops_served": True,    # All demand stops covered
    "depot_start_end": True      # All routes start/end at depot
}