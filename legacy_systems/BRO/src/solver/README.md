# VRP Solver Package

**Person 1: VRP Solver Core Developer**

This package implements the core Vehicle Routing Problem (CVRP) solver for the bus route optimization system using Google OR-Tools.

## Files Structure

```
solver/
├── __init__.py                 # Package initialization
├── vrp_solver.py              # Main CVRP solver implementation
├── constraints.py             # Capacity and demand constraints
├── objective_functions.py     # Optimization objectives
├── solver_config.py          # Configuration parameters
├── demo_solver.py            # Demo without OR-Tools dependency
├── test_data_loading.py      # Data validation tests
└── README.md                 # This file
```

## Key Components

### 1. VRPSolver (vrp_solver.py)
- Main CVRP implementation using OR-Tools
- Loads data from `final_model_data.json`
- Handles capacity constraints and demand fulfillment
- Generates optimized bus routes

### 2. ConstraintManager (constraints.py)
- Manages capacity constraints (bus capacity limits)
- Handles time constraints (max route duration)
- Validates solution feasibility

### 3. ObjectiveManager (objective_functions.py)
- Defines optimization objectives (minimize time/distance)
- Handles multi-objective optimization
- Calculates solution quality metrics

### 4. SolverConfig (solver_config.py)
- Configuration parameters for solver
- Different config profiles (fast, quality, default)

## Usage

### With OR-Tools (Production)
```python
from solver import VRPSolver

# Initialize solver
solver = VRPSolver('../OR_Tools/final_model_data.json')

# Solve the problem
solution = solver.solve()

if solution:
    print(f"Buses used: {solution['summary']['total_buses_used']}")
    for route in solution['optimized_routes']:
        print(f"{route['route_id']}: {route['students_served']} students")
```

### Demo Mode (Without OR-Tools)
```python
from demo_solver import VRPSolverDemo

# Run demo
solver = VRPSolverDemo('../OR_Tools/final_model_data.json')
solution = solver.generate_mock_solution()
```

## Data Requirements

The solver expects `final_model_data.json` with:
- `stops`: List of bus stop names
- `stop_to_index`: Mapping of stop names to indices
- `time_matrix`: 34x34 travel time matrix
- `fleet`: Bus fleet configuration

## Installation

```bash
# Install OR-Tools
pip install ortools==9.8.3296

# Or use requirements from OR_Tools directory
pip install -r ../OR_Tools/requirements.txt
```

## Testing

```bash
# Test data loading
python3 test_data_loading.py

# Run demo solver
python3 demo_solver.py

# Run full solver (requires OR-Tools)
python3 vrp_solver.py
```

## Output Format

The solver returns optimized routes in this format:
```json
{
  "optimized_routes": [
    {
      "route_id": "Route_1",
      "bus_id": "Bus1",
      "stops": ["COLLEGE CAMPUS", "Stop_A", "Stop_B", "COLLEGE CAMPUS"],
      "total_time": 45,
      "students_served": 38,
      "capacity_utilization": 0.76
    }
  ],
  "summary": {
    "total_buses_used": 8,
    "total_time": 320,
    "total_students": 450,
    "average_route_time": 40
  }
}
```

## Key Features

✅ **Complete CVRP Implementation**: Uses OR-Tools for optimal routing
✅ **Capacity Constraints**: Ensures buses don't exceed capacity
✅ **Time Optimization**: Minimizes total travel time
✅ **Demand Generation**: Creates realistic student demand data
✅ **Solution Validation**: Checks constraint compliance
✅ **Multiple Objectives**: Supports different optimization goals
✅ **Configurable**: Multiple solver configurations available

## Integration

This solver integrates with:
- **Data Pipeline**: Reads from OR_Tools/final_model_data.json
- **Visualization**: Outputs format compatible with frontend
- **Testing**: Comprehensive validation suite
- **Configuration**: Multiple scenario support

## Performance

- **Problem Size**: 34 stops, 15 buses, ~500 students
- **Solve Time**: ~30 seconds (configurable)
- **Solution Quality**: Optimal or near-optimal routes
- **Constraints**: All capacity and time limits respected

This implementation fulfills Person 1's role as the VRP Solver Core Developer, providing the critical missing optimization engine for the bus route optimization system.
