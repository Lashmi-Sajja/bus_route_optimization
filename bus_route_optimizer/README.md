# Bus Route Optimization System

Production-ready school bus route optimization using Google OR-Tools.

## Features

- ✅ Optimizes routes for 15 buses serving 34 stops
- ✅ Minimizes total travel time while respecting capacity limits  
- ✅ Uses realistic student demand (5-25 students per stop)
- ✅ Provides detailed output with routes, capacity utilization, and timing
- ✅ Exports complete results to JSON

## Quick Start

```bash
# Method 1: Simple runner
uv run python run.py

# Method 2: Module execution  
uv run python -m bus_optimizer.main
```

## Sample Output

```
🚌 Bus Route Optimization System
==================================================
📊 Loading data...
   Stops: 34
   Buses: 15
   Total demand: 466 students

🔄 Solving optimization...

✅ Optimization Complete!
==================================================
📈 Summary:
   Buses used: 10
   Students served: 466
   Total time: 1135 minutes
   Average capacity: 93.2%

🚌 Route Details:
   Bus_1: 50 students, 166 min, 100.0% capacity
      Route: COLLEGE CAMPUS → LANGAR HOUSE → LINGAMPALLY X ROADS → PATANCHERU → COLLEGE CAMPUS
   ...
```

## Output Files

- **Console**: Formatted summary with routes and performance metrics
- **optimization_results.json**: Complete solution data including:
  - Individual bus routes with stop-by-stop details
  - Students picked up at each stop
  - Time and capacity utilization per route
  - Overall summary statistics

## JSON Structure

```json
{
  "routes": [
    {
      "bus_id": "Bus_1",
      "stops": [
        {"stop": "COLLEGE CAMPUS", "students": 0},
        {"stop": "LANGAR HOUSE", "students": 5},
        ...
      ],
      "total_time_minutes": 166,
      "students_served": 50,
      "capacity_utilization": 1.0
    }
  ],
  "summary": {
    "total_buses_used": 10,
    "total_time_minutes": 1135,
    "total_students_served": 466,
    "average_capacity_utilization": 0.932
  }
}
```

## Technical Details

- **Algorithm**: Capacitated Vehicle Routing Problem (CVRP) using OR-Tools
- **Objective**: Minimize total travel time
- **Constraints**: 50 students max per bus, all demand must be served
- **Solver**: Google OR-Tools with 30-second time limit
- **Data Source**: Integrated from existing BRO system time matrices

## Requirements

- Python 3.11+
- OR-Tools (automatically installed via uv)
- Input data from `../BRO/OR_Tools/final_model_data.json`
