
# Problem Statement
Design and implement an intelligent software system that optimizes college bus routes by analyzing student pickup locations, bus capacities, and travel paths. The system should automatically generate efficient one-way bus routes that minimize travel time while ensuring complete student coverage. It should also provide clear visual route maps and performance reports to help administrators understand and manage the transportation system effectively.

# Instructions
1. Data Preparation and Setup
Collect student transportation data including:
- Student ID
- Student name
- Pickup location
Store this data in a CSV file (students.csv)
Create a fleet configuration file (fleet_config.yaml) specifying:
- Number of buses
- Capacity of each bus

2. Data Ingestion and Processing Module
Read and validate the student data file
Identify all unique pickup stops from student locations
Prepare internal data structures for route optimization

3. Route Optimization Engine
Model the routing problem as a Capacitated Vehicle Routing Problem (CVRP)
Generate optimized one-way routes starting from the bus starting stop to the college
Ensure:
- Minimum total travel time
- No bus exceeds its capacity
- All pickup stops are covered

4. Student Assignment Module
Assign each student to:
- A specific bus
Ensure 100% student coverage without duplication or omission

5. Visualization Module
Generate clear route visualizations for each bus
Display:
- Sequence of stops
- Number of students per stop
- Route flow in an easy-to-understand “tube map” style
Export each route map as an image file

6. Reporting and Output Generation
Generate the following output files:
- optimized_routes.json – detailed route definitions(for each route, student name, student roll number, pick up location)
- student_assignments.csv – student-to-route mapping
- route_summary.csv – route-level statistics (time, capacity usage)
Compare optimized routes with existing routes (if available) to show improvements

7. System Validation
Verify that:
- All students are assigned correctly
- Capacity constraints are respected
- Routes are logically sequenced
Ensure outputs are consistent, readable, and usable by administrators

