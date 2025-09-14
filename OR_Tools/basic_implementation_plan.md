# Bus Route Optimization - Basic Implementation Plan

## Project Objective
Optimize existing 15-bus system into 2-bus solution using OR-Tools with metro-style visualization.

## Selected Routes for Optimization

### Routes 1 & 2 (Primary Solution)
- **Route 1**: 35 students, 12 stops
- **Route 2**: 33 students, 10 stops
- **Total**: 68 students (fits within 2×55 capacity)
- **Common Stops**: MIYAPUR, MIYAPUR ALLWYN COLONY 'X' ROAD

## Implementation Steps

### Step 1: Data Processing
- Extract Routes 1 & 2 from `route_stops_with_students.csv`
- Map student counts from `student_data.csv`
- Build time matrix from `filtered_edge_costs.csv`
- Create stop coordinates from `locations_with_coords.csv`

### Step 2: OR-Tools Configuration
- Set up Vehicle Routing Problem (VRP)
- Configure constraints:
  - Bus capacity: <55 students each
  - Depot: COLLEGE CAMPUS (start/end point)
  - Time windows: 8:00-8:15 AM
- Optimize for minimal travel time

### Step 3: Route Optimization
- Apply passenger unit transformation
- Handle shared stops efficiently
- Generate optimal stop sequences
- Ensure capacity compliance

### Step 4: Visualization
- Create London Underground/Hyderabad Metro style map
- Blue line (Route 1), Red line (Route 2)
- Mark shared stops with special symbols
- Show student counts at each stop

### Step 5: Results Generation
- Parse OR-Tools solution
- Generate route summaries
- Create performance metrics
- Output final reports

## Expected Outputs

### Technical Files
- `optimized_routes.json`: OR-Tools solution
- `time_matrix.json`: Distance/time data
- `student_assignments.csv`: Individual allocations

### Visualization
- `metro_route_map.html`: Interactive route visualization
- Professional schematic network diagram
- Color-coded bus lines with stop markers

### Reports
- `optimization_summary.txt`: Performance metrics
- Route efficiency analysis
- Capacity utilization statistics

## Key Constraints
- Bus capacity: Maximum 55 students per bus
- Route coverage: All students must be assigned
- Depot constraint: Both buses start/end at COLLEGE CAMPUS
- Shared stops: Utilize MIYAPUR connections for efficiency

## Success Metrics
- ✓ 68 students served across 2 buses
- ✓ Both buses under 55 student capacity
- ✓ Minimized total travel time
- ✓ Professional metro-style visualization
- ✓ 87% reduction in fleet size (from 15 to 2 buses for pilot)

## Data Sources
- `route_stops_with_students.csv`: Stop-wise student distribution
- `student_data.csv`: Individual student route assignments
- `filtered_edge_costs.csv`: Travel times between stops
- `locations_with_coords.csv`: Stop coordinates for mapping
