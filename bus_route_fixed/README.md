# Bus Route Fixed - Corrected Student Drop-off System

A corrected implementation of the bus route optimization system that properly handles student drop-off allocation according to the problem statement.

## Key Corrections

✅ **Drop-off System**: Routes from depot to student destinations (not pickup)  
✅ **Terminus Routes**: Routes end at final stop (no return to depot)  
✅ **Student Allocation**: Pre-allocated students to specific stops  
✅ **Capacity Logic**: Capacity decreases as students are dropped off  
✅ **Geographic Coherence**: Directionally coherent movement patterns  
✅ **Optimization Target**: Minimizes depot-to-terminus travel time  

## Quick Start

```bash
# Run the corrected system
uv run python run.py

# Or run as module
uv run python -m src.bus_route_fixed.main
```

## System Architecture

### Core Components

1. **StudentAllocationLoader**: Loads pre-allocated student-to-stop assignments
2. **GeographicOptimizer**: Ensures directionally coherent routes using geographic clustering
3. **RoutePlanner**: Plans drop-off routes with proper capacity handling
4. **Main System**: Orchestrates the complete optimization process

### Key Differences from Original

| Aspect | Original (Incorrect) | Fixed Version |
|--------|---------------------|---------------|
| Problem Type | Pickup VRP | Drop-off Allocation |
| Route Structure | Circular (return to depot) | Linear (terminus) |
| Capacity Logic | Decreases with pickup | Decreases with drop-off |
| Student Assignment | Dynamic optimization | Pre-allocated |
| Geographic Flow | Mathematical only | Directionally coherent |
| Optimization Goal | Total system time | Depot-to-terminus time |

## Output

The system generates:
- **Console Output**: Route summary with terminus times and capacity utilization
- **JSON Export**: Complete solution with student allocations and validation results

## Sample Output

```
🚌 Bus Route Drop-off Optimization System
==================================================
📊 Loading data...
   Students: 466
   Stops: 34  
   Buses: 15

🔄 Planning drop-off routes...

✅ Route Planning Complete!
==================================================
📈 Summary:
   Buses used: 10
   Students served: 466
   Total terminus time: 892 minutes
   Average capacity: 93.2%

🚌 Route Details:
   Bus_1: 50 students, 89 min, 100.0% capacity
      Route: COLLEGE CAMPUS → LANGAR HOUSE → PATANCHERU
```

## Technical Implementation

- **Algorithm**: Geographic clustering + nearest neighbor optimization
- **Constraints**: Bus capacity limits, student pre-allocation
- **Objective**: Minimize depot-to-terminus travel time per route
- **Validation**: Capacity compliance, coverage verification, directional coherence

## Dependencies

- pandas: Data manipulation
- numpy: Numerical computations  
- scikit-learn: Geographic clustering
- geopy: Distance calculations
