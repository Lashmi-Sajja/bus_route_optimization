# College Bus Route Optimization System - Generic Specifications

**Version:** 1.0  
**Date:** November 7, 2025  
**Applicability:** Any Educational Institution  

---

## 1. System Overview

### 1.1 Purpose
This system optimizes bus routes for any college or educational institution with:
- **X students** requiring transportation
- **Y buses** available in the fleet
- **Z bus stops** across the service area (system managed)
- **1 depot** (college campus) as starting point
- **Y terminus points** where buses end their routes

### 1.2 Core Objective
Minimize total travel time while ensuring:
- All X students are transported
- No bus exceeds its capacity limit
- All routes start at college campus
- Each route ends at its designated terminus (not returning to depot)
- Optimal distribution of students across available buses

### 1.3 Route Structure
```
College Campus (Depot) → Stop 1 → Stop 2 → ... → Stop N → Terminus
```
**Note:** Buses do NOT return to college campus after completing pickups.

---

## 2. User Input Requirements

### 2.1 Required User Inputs (Only 2 files needed)

#### 2.1.1 Student Data (`students.csv`)
**Purpose:** List of all X students requiring transportation

```csv
student_id,student_name,pickup_location,year,department
S001,John Doe,Kondapur,2,CSE
S002,Jane Smith,Gachibowli,1,ECE
S003,Mike Johnson,Hitech City,3,MECH
S004,Sarah Wilson,Madhapur,4,CSE
...
[X rows total]
```

**Required Fields:**
- `student_id`: Unique identifier for each student
- `student_name`: Full name of the student  
- `pickup_location`: Area/locality where student needs pickup
- `year`: Academic year (1-4)
- `department`: Academic department code

#### 2.1.2 Fleet Configuration (`fleet_config.yaml`)
**Purpose:** Bus fleet information (only if different from defaults)

```yaml
# Fleet Configuration
fleet:
  total_buses: Y                    # Number of available buses
  bus_capacity: 50                  # Students per bus (default: 50)
  bus_details:                      # Optional: specific bus info
    - bus_id: "Bus_001"
      capacity: 50
      terminus: "Kondapur Terminal"
    - bus_id: "Bus_002" 
      capacity: 45
      terminus: "Gachibowli Terminal"
    # ... Y buses total

# Optional: Custom Parameters
optimization:
  max_route_time: 120               # Maximum minutes per route (default: 120)
  time_limit_seconds: 300           # Optimization time limit (default: 300)
```

**Default Values (if file not provided):**
- Bus capacity: 50 students per bus
- Max route time: 120 minutes
- Optimization time: 300 seconds

### 2.2 System-Managed Data (No user input required)

The system automatically manages:
- **Stop coordinates and locations** (Z stops)
- **Travel time matrices** between all stops
- **Terminus assignments** for each route
- **Geographic clustering** of pickup locations
- **Route optimization algorithms**

---

## 3. System Processing Workflow

### 3.1 Automatic Data Processing
```
1. User provides: students.csv + fleet_config.yaml (optional)
2. System extracts unique pickup locations from student data
3. System geocodes locations to get coordinates (Z stops)
4. System generates travel time matrix automatically
5. System assigns terminus points based on geographic clusters
6. System runs optimization algorithm
7. System generates optimized routes and assignments
```

### 3.2 Route Generation Logic
```
For each of Y buses:
1. Start at College Campus (depot)
2. Visit assigned stops in optimal order
3. Pick up students at each stop
4. End at designated terminus (furthest/most logical endpoint)
5. Bus stays at terminus (does not return to campus)
```

---

## 4. Output Specifications

### 4.1 Primary Output Files

#### 4.1.1 Optimized Routes (`optimized_routes.json`)
**Purpose:** Complete optimization results with all Y routes

```json
{
  "metadata": {
    "college_name": "Auto-detected or Generic",
    "optimization_date": "2025-11-07T17:28:18Z",
    "total_students": X,
    "total_buses_used": Y,
    "total_stops_generated": Z,
    "optimization_time_seconds": 45.2
  },
  "routes": [
    {
      "route_id": "Route_1",
      "bus_id": "Bus_001",
      "route_type": "depot_to_terminus",
      "route_sequence": [
        {
          "stop_id": "DEPOT",
          "stop_name": "College Campus",
          "arrival_time": "07:00:00",
          "departure_time": "07:00:00",
          "students_pickup": 0,
          "students_onboard": 0,
          "stop_type": "depot"
        },
        {
          "stop_id": "ST001",
          "stop_name": "Kondapur",
          "arrival_time": "07:25:00",
          "departure_time": "07:27:00",
          "students_pickup": 12,
          "students_onboard": 12,
          "stop_type": "pickup"
        },
        {
          "stop_id": "ST002", 
          "stop_name": "Hitech City",
          "arrival_time": "07:35:00",
          "departure_time": "07:37:00",
          "students_pickup": 8,
          "students_onboard": 20,
          "stop_type": "pickup"
        },
        {
          "stop_id": "TERM001",
          "stop_name": "Kondapur Terminal",
          "arrival_time": "07:45:00",
          "departure_time": null,
          "students_pickup": 0,
          "students_onboard": 20,
          "stop_type": "terminus"
        }
      ],
      "route_summary": {
        "total_students_served": 20,
        "total_time_minutes": 45,
        "total_distance_km": 18.5,
        "capacity_utilization": 0.40,
        "stops_visited": 2,
        "terminus_location": "Kondapur Terminal"
      }
    }
  ],
  "system_summary": {
    "total_routes_generated": Y,
    "total_students_served": X,
    "total_stops_created": Z,
    "average_capacity_utilization": 0.89,
    "optimization_improvement": {
      "total_time_minutes": 1425,
      "average_route_time": 95.2,
      "efficiency_score": 0.89
    }
  }
}
```

#### 4.1.2 Student Assignments (`student_assignments.csv`)
**Purpose:** Final assignment of each student to route and pickup stop

```csv
student_id,student_name,assigned_route,pickup_stop,pickup_time,bus_id,terminus
S001,John Doe,Route_1,Kondapur,07:25:00,Bus_001,Kondapur Terminal
S002,Jane Smith,Route_3,Gachibowli,07:30:00,Bus_003,Gachibowli Terminal
S003,Mike Johnson,Route_1,Hitech City,07:35:00,Bus_001,Kondapur Terminal
...
[X rows total - one for each student]
```

#### 4.1.3 Route Summary (`route_summary.csv`)
**Purpose:** Management overview of all routes

```csv
route_id,bus_id,students_count,stops_count,total_time_min,distance_km,capacity_util,terminus
Route_1,Bus_001,20,2,45,18.5,0.40,Kondapur Terminal
Route_2,Bus_002,35,4,65,28.2,0.70,Gachibowli Terminal
Route_3,Bus_003,48,6,85,35.8,0.96,Madhapur Terminal
...
[Y rows total - one for each route]
```

### 4.2 Visualization Outputs

#### 4.2.1 Route Maps
- **Individual Route Maps:** `route_{route_id}_map.png`
- **System Overview Map:** `all_routes_overview.png`
- **Format:** PNG, SVG, PDF available
- **Style:** Professional tube map with terminus clearly marked

#### 4.2.2 Interactive Dashboard (`dashboard.html`)
- Complete system visualization
- Route-by-route exploration
- Student assignment lookup
- Performance metrics display

---

## 5. Usage Instructions

### 5.1 Basic Usage (Minimum Input)
```bash
# Only student data required - system uses defaults
python optimize_routes.py --students students.csv

# Output: All routes optimized with default 50-capacity buses
```

### 5.2 Custom Fleet Configuration
```bash
# With custom bus configuration
python optimize_routes.py \
  --students students.csv \
  --fleet fleet_config.yaml

# Output: Routes optimized with specified bus capacities
```

### 5.3 Quick Commands
```bash
# Standard optimization
python optimize_routes.py --input students.csv --output results/

# With custom bus count and capacity
python optimize_routes.py \
  --input students.csv \
  --buses 15 \
  --capacity 45 \
  --output results/

# Batch processing multiple student files
python batch_optimize.py --input-dir data/ --output-dir results/
```

---

## 6. System Behavior Examples

### 6.1 Small College Example
**Input:**
- 150 students from 8 different areas
- 4 buses available (default 50 capacity each)

**System Processing:**
- Identifies 8 unique pickup locations
- Creates 4 routes with terminus points
- Assigns students optimally across routes

**Output:**
- Route 1: Campus → Area A → Area B → Terminus B (38 students)
- Route 2: Campus → Area C → Area D → Terminus D (42 students)  
- Route 3: Campus → Area E → Area F → Terminus F (35 students)
- Route 4: Campus → Area G → Area H → Terminus H (35 students)

### 6.2 Large University Example
**Input:**
- 1200 students from 25 different areas
- 25 buses available (50 capacity each)

**System Processing:**
- Identifies 25 unique pickup locations
- Clusters nearby areas for efficient routing
- Creates 25 routes with optimal terminus assignments

**Output:**
- 25 routes, each serving 2-4 pickup areas
- Each route ends at the furthest pickup location (terminus)
- Average 48 students per bus (96% capacity utilization)

---

## 7. Configuration Options

### 7.1 Default System Parameters
```yaml
# Automatically applied if not specified
defaults:
  bus_capacity: 50
  max_route_time: 120
  optimization_time_limit: 300
  depot_location: "College Campus"
  route_type: "depot_to_terminus"
```

### 7.2 Customizable Parameters
```yaml
# User can override in fleet_config.yaml
customizable:
  bus_capacity: 30-80        # Students per bus
  max_route_time: 60-180     # Minutes per route
  optimization_time: 60-900  # Seconds for optimization
```

### 7.3 Scaling Guidelines
| Students (X) | Recommended Buses (Y) | Expected Stops (Z) | Processing Time |
|--------------|----------------------|-------------------|-----------------|
| 50-200       | 2-5                  | 5-15              | < 30 seconds    |
| 200-500      | 5-12                 | 10-25             | < 2 minutes     |
| 500-1000     | 12-25                | 20-40             | < 5 minutes     |
| 1000-2000    | 25-45                | 35-60             | < 10 minutes    |
| 2000+        | 45+                  | 50+               | < 20 minutes    |

---

## 8. Quality Assurance

### 8.1 Automatic Validations
- ✅ All X students assigned to exactly one route
- ✅ No bus exceeds its capacity limit
- ✅ All routes start at college campus
- ✅ Each route has a valid terminus
- ✅ Total capacity ≥ Total students (Y × capacity ≥ X)
- ✅ All pickup locations are valid and reachable

### 8.2 Output Guarantees
- **100% Student Coverage:** Every student gets a bus assignment
- **Capacity Compliance:** No overloaded buses
- **Route Feasibility:** All routes are practically executable
- **Terminus Logic:** Each route ends at a logical terminus point
- **Time Constraints:** All routes complete within specified time limits

### 8.3 Error Handling
```
Common Issues and Auto-Resolution:

1. Too many students for available buses
   → System suggests minimum buses needed

2. Invalid pickup locations  
   → System flags unrecognized locations for review

3. Optimization timeout
   → System returns best solution found within time limit

4. Unbalanced routes
   → System redistributes students for better balance
```

---

## 9. Advanced Features

### 9.1 Intelligent Terminus Selection
- **Geographic Logic:** Terminus is typically the furthest pickup point
- **Practical Considerations:** Major transport hubs or bus stations
- **Custom Override:** Users can specify preferred terminus locations

### 9.2 Route Optimization Strategies
- **Time Minimization:** Primary objective (shortest total time)
- **Distance Optimization:** Secondary objective (fuel efficiency)
- **Load Balancing:** Distribute students evenly across buses
- **Geographic Clustering:** Group nearby pickup locations

---

## 10. Integration and Deployment

### 10.1 Standalone Deployment
```bash
# Install and run locally
pip install bus-route-optimizer
bus-optimize --students data/students.csv --output results/
```

### 10.2 Web Interface Deployment
```bash
# Launch web interface
python web_interface.py
# Access at: http://localhost:8080
# Upload students.csv through web form
```

### 10.3 API Integration
```python
# Python API usage
from bus_optimizer import RouteOptimizer

optimizer = RouteOptimizer()
results = optimizer.optimize(
    students_file="students.csv",
    buses=15,
    capacity=50
)
print(results.summary())
```

---

**Summary:**
This system requires minimal user input (just student data and optional fleet configuration) and automatically handles all complex routing decisions. The key difference from traditional systems is that buses end at terminus points rather than returning to the depot, making it more practical for real-world college transportation scenarios.
