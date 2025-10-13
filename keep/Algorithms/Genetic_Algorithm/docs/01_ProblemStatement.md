# Bus Route Optimization System

## Problem
Design an intelligent system that assigns students to buses and generates optimal pickup routes to minimize total travel time while satisfying all operational constraints.

## Input
- **Buses**: ID, capacity, fixed routes, time windows, depot location
- **Stops**: ID, student count, preferred pickup times
- **Network**: Distance and time matrices between all locations

## Constraints
**Hard (Required)**:
- Bus capacity limits
- All stops must be served
- Fixed route requirements
- Time window compliance
- All routes end at campus depot
- All students assigned

**Soft (Optimize)**:
- Minimize total travel time
- Balance workload across buses
- Reduce student waiting time

## Output
- Bus-to-route assignments
- Optimal stop sequences
- Student allocation per stop
- Pickup/arrival schedules

## Solution Approach
**Genetic Algorithm** implementation with:
- Route encoding as chromosomes
- Crossover/mutation for route exploration
- Multi-objective fitness function
- Real-time re-optimization capability

## Success Metrics
- 100% stop coverage
- 15-20% travel time reduction
- ≥80% bus utilization
- Acceptable runtime performance

This is a **Capacitated Vehicle Routing Problem with Time Windows (CVRPTW)** variant requiring 
sophisticated optimization due to multiple buses, varying capacities, and competing objectives.
