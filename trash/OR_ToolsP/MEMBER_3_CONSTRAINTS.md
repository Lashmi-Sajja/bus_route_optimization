# Member 3: OR-Tools VRP Solver - Complete Constraints Documentation

## 🎯 **Primary Constraints (From Implementation Plan)**

### **Vehicle Constraints**
- **Number of Buses**: 2 vehicles (Bus 1, Bus 2)
- **Bus Capacity**: 
  - Bus 1: 52 students maximum (Route 1)
  - Bus 2: 45 students maximum (Route 2)
- **Vehicle Type**: School buses with fixed capacity limits

### **Route Constraints**
- **Depot Constraint**: All routes start from COLLEGE CAMPUS
- **Route Coverage**: Must serve Routes 1 & 2 from route_data.json
- **Stop Order**: Follow exact ascending order from route_data.json
- **End Point**: All routes end at COLLEGE CAMPUS (pickup scenario)

### **Student Constraints**
- **Total Students**: 97 students (52 + 45)
- **Student Assignment**: Each student assigned to exactly one bus
- **Pickup Requirement**: All students with count > 0 must be picked up
- **No Split Deliveries**: Students at same stop go on same bus

## 🕐 **Time Constraints**

### **Travel Time Matrix**
- **Source**: Main time_matrix.json file
- **Real Travel Times**: Use actual distance/time data between stops
- **Time Window**: 8:00-8:15 AM pickup window (from implementation plan)
- **Maximum Route Time**: No explicit limit but optimize for efficiency

### **Operational Constraints**
- **Sequential Stops**: Must visit stops in route_data.json order
- **No Backtracking**: Follow predefined route sequence
- **Pass-Through Allowed**: Can pass through stops with 0 students

## 📊 **Optimization Objectives**

### **Primary Objective**
- **Minimize Total Travel Time**: Sum of all route times
- **Route Efficiency**: Shortest path following constraints

### **Secondary Objectives**
- **Balance Student Load**: Distribute students efficiently between buses
- **Minimize Maximum Route Duration**: Fairness between routes
- **Capacity Utilization**: Maximize bus capacity usage

## 🚫 **Hard Constraints (Cannot be Violated)**

### **Capacity Constraints**
```python
# Bus 1 capacity constraint
sum(students_on_bus_1) <= 52

# Bus 2 capacity constraint  
sum(students_on_bus_2) <= 45
```

### **Coverage Constraints**
```python
# All students must be picked up
for stop in route_data:
    if student_count[stop] > 0:
        must_visit(stop) == True
```

### **Route Sequence Constraints**
```python
# Must follow exact order from route_data.json
for route in [route_1, route_2]:
    visit_order = route_data[route]["stops"]
    # Cannot change this order
```

### **Depot Constraints**
```python
# All buses start and end at college
for bus in [bus_1, bus_2]:
    start_location[bus] == "COLLEGE CAMPUS"
    end_location[bus] == "COLLEGE CAMPUS"
```

## 🔧 **Implementation Constraints**

### **Data Source Constraints**
- **Route Data**: Must use ../route_data.json
- **Time Matrix**: Must use ../time_matrix.json
- **Student Counts**: From route_data.json student_counts field
- **Coordinates**: Available but not required for optimization

### **Output Format Constraints**
```json
{
  "optimization_type": "FINAL_PICKUP_SOLUTION",
  "total_students": 97,
  "routes": [
    {
      "bus_id": 1,
      "total_students": 52,
      "total_time": 209.8,
      "start_point": "First_Stop",
      "end_point": "COLLEGE CAMPUS",
      "sequence": [...]
    }
  ]
}
```

## ⚠️ **Soft Constraints (Preferences)**

### **Time Preferences**
- **Minimize Route Duration**: Prefer shorter routes
- **Balance Route Times**: Avoid one very long route
- **Realistic Timing**: 3-6 hours per route acceptable

### **Operational Preferences**
- **High Capacity Utilization**: Prefer 80%+ capacity usage
- **Minimize Empty Stops**: Reduce pass-through stops
- **Driver Convenience**: Clear, simple route instructions

## 🔍 **Constraint Validation**

### **Pre-Optimization Checks**
1. ✅ Route data loaded successfully
2. ✅ Time matrix matches route stops
3. ✅ Student counts sum correctly
4. ✅ All stops have valid coordinates

### **Post-Optimization Validation**
1. ✅ Total students = 97 (52 + 45)
2. ✅ No capacity violations
3. ✅ All stops with students visited
4. ✅ Routes end at COLLEGE CAMPUS
5. ✅ Stop order matches route_data.json

## 📋 **Constraint Implementation Status**

### **✅ Implemented Constraints**
- [x] Vehicle capacity limits (52, 45)
- [x] Depot start/end at COLLEGE CAMPUS
- [x] Route sequence from route_data.json
- [x] Real travel times from time_matrix.json
- [x] Student pickup requirements
- [x] Output format compliance

### **⚠️ Partially Implemented**
- [~] Time window constraints (8:00-8:15 AM)
- [~] Maximum route duration limits
- [~] Load balancing optimization

### **❌ Not Implemented**
- [ ] Dynamic time windows
- [ ] Driver break constraints
- [ ] Fuel consumption limits
- [ ] Weather/traffic adjustments

## 🎯 **Final Solution Compliance**

### **Current Solution Status**
- **Bus 1**: 52/52 students (100% capacity) ✅
- **Bus 2**: 45/45 students (100% capacity) ✅
- **Total Coverage**: 97/97 students (100%) ✅
- **Route Times**: 3.5-5 hours (Realistic) ✅
- **Data Sources**: Correct files used ✅

### **Ready for Integration**
- File: `FINAL_PICKUP_SOLUTION.json`
- Status: All major constraints satisfied
- Next: Member 4 (Visualization) & Member 5 (Integration)

---
*Member 3 Constraints Documentation - Complete*
*Generated: 2025-09-14 11:56*
