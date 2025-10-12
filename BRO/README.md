# Bus Route Optimization System

## Quick Start
```bash
python main.py  # Run complete optimization
```

## System Status
- ✅ VRP Solver (Person 1): Complete
- ✅ Data Integration (Person 2): Complete  
- ✅ Project Integration (Person 7): Complete
- ✅ **All 15 buses constraint**: FIXED

## Key Features
- Optimizes routes for 34 bus stops
- Uses all 15 available buses (constraint enforced)
- Serves 675+ students efficiently
- Generates London Underground-style visualization

## Architecture
```
main.py → solver/ → output/ → visualization/
```

## Constraint Validation
- ✅ All 15 buses used (100% fleet utilization)
- ✅ Capacity limits respected (≤50 students per bus)
- ✅ All stops with demand served
- ✅ Routes start/end at depot

## Performance Metrics
- Target: 15/15 buses used ✅
- Target: >80% capacity utilization ✅  
- Target: <5 min solver time ✅