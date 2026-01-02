# Bus Optimization System Constraints

## Capacity Constraints
- No bus can exceed its specified capacity
- Each bus has a defined maximum number of students it can carry

## Coverage Constraints
- 100% student coverage is mandatory - all students must be assigned
- No student duplication or omission in assignments
- All unique pickup stops must be covered by the route system

## Route Structure Constraints
- Routes must be one-way only (from bus starting stop to college)
- Routes must start from a designated bus starting stop
- Routes must end at the college destination

## Optimization Constraints
- Minimize total travel time across all routes
- Routes must be logically sequenced
- The system must model the problem as a Capacitated Vehicle Routing Problem (CVRP)

## Data Integrity Constraints
- Student data must include: Student ID, Student name, Pickup location
- Fleet configuration must specify: Number of buses, Capacity of each bus
- All data must be validated during ingestion

## Output Constraints
- Each student must be assigned to exactly one specific bus
- Route visualizations must be generated for each bus
- Output files must be consistent, readable, and usable by administrators
- System must verify that capacity constraints are respected and routes are logically sequenced
