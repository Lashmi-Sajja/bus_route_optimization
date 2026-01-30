# Genetic Approach - Smart Route Optimization

This folder contains the smart route optimization solution using genetic algorithm principles.

## Main File:
- `smart_route_optimizer.py` - Smart stop removal and student reassignment algorithm

## Key Features:
- **Maintains original stop order** - No reordering, only removal
- **Smart student transfers** - Properly calculates and displays transferred students
- **Threshold-based removal** - Only removes stops with < 3 students
- **Route preservation** - Maintains 80%+ of original stops

## Results:
- **42 stops removed** across 16 routes
- **81.9% average route preservation**
- **Proper student accounting** - All transfers tracked and displayed
- **Efficiency improvements** without major disruption

## Output Files:
- `smart_optimized_routes/` - Individual optimized route files showing:
  - Original vs optimized routes
  - Student counts with transfers
  - Removed stops and reassignments

## Usage:
```bash
python3 smart_route_optimizer.py
```

## Dependencies:
- Requires `happy_ride/data/` folder with route and student data
- Uses `happy_ride/src/data_processor.py` for data loading
