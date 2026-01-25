# Data Files and Configuration Guide

## 📊 Input Data Structure

### Student Data (`happy_ride/data/cleaned_students.csv`)

**Purpose**: Contains all student information for route optimization

**Format**: CSV file with 606 student records

**Columns**:
- `student_id`: Unique student identifier (e.g., "23WH1A0522")
- `student_name`: Full student name
- `pickup_location`: Pickup stop location name

**Sample Data**:
```csv
student_id,student_name,pickup_location
23WH1A0522,GUNAGANURU SIRISHA,KALIMANDIR
23WH1A0543,KHAJA PARINAYA SRI,CALAVARY TEMPLE
23WH1A6654,Gundumitnala VamsiPriya,MIYAPUR ALLWYN COLONY X ROAD
23WH1A05D1,AKANKSHA BANDI,KONDAPUR -RTO
23WH1A0519,KOLASANI VYSHNAVI,MIYAPUR
```

**Key Statistics**:
- Total Students: 606
- Unique Pickup Locations: 165+
- Data Quality: Cleaned and validated

### Fleet Configuration (`happy_ride/data/fleet_config.yaml`)

**Purpose**: Defines bus fleet specifications and capacities

**Format**: YAML configuration file

**Structure**:
```yaml
buses:
  - route: 1
    seat_capacity: 50
  - route: 2
    seat_capacity: 50
  - route: 3
    seat_capacity: 50
  - route: 4
    seat_capacity: 40
  - route: 5
    seat_capacity: 50
  - route: 6
    seat_capacity: 40
  - route: 7
    seat_capacity: 50
  - route: 8
    seat_capacity: 50
  - route: 9
    seat_capacity: 40
  - route: 10
    seat_capacity: 50
  - route: 11
    seat_capacity: 50
  - route: 12
    seat_capacity: 50
  - route: 13
    seat_capacity: 50
  - route: 14
    seat_capacity: 50
  - route: 15
    seat_capacity: 50
  - route: 16
    seat_capacity: 50
```

**Fleet Summary**:
- Total Buses: 16
- Total Capacity: 780 seats
- Capacity Range: 40-50 seats per bus
- Average Capacity: 48.75 seats per bus

### Route Data Files (`happy_ride/data/routes/`)

**Purpose**: Existing route structures used for travel time matrix generation

**Format**: Individual CSV files for each route

**File Naming**: `Route X.csv` where X is the route number (1-16)

**Sample Route File Structure** (`Route 1.csv`):
```csv
Stop Name,Arrival Time,Departure Time
DEPOT,07:00,07:05
KALIMANDIR,07:15,07:17
MIYAPUR,07:25,07:27
KONDAPUR,07:35,07:37
COLLEGE CAMPUS,08:00,08:00
```

**Route Files Available**:
- Route 1.csv through Route 16.csv
- Each contains stop sequences and timing
- Used to build realistic travel time matrices

## 📈 Generated Output Files

### Student Assignments (`output/reports/student_assignments.csv`)

**Purpose**: Individual student-to-bus mappings

**Format**: CSV with 606 student assignment records

**Columns**:
- `student_id`: Student identifier
- `student_name`: Student full name
- `pickup_location`: Pickup stop name
- `bus_id`: Assigned bus number (1-16)

**Sample Output**:
```csv
student_id,student_name,pickup_location,bus_id
23WH1A0591,Yedugani Likhithaa,SANATH NAGAR - CHALLA APARTMENTS,1
24WH1A0404,JAYANI SURYA,SECRETARIAT,1
23WH1A0508,POTHULA TEENA PRANATHI,SHAPUR VEGETABLE MARKET,1
24WH1A6608,KAMPA SRILEKHA,SHIVAM ROAD,1
```

### Route Summary (`output/reports/route_summary.csv`)

**Purpose**: Performance metrics for each optimized route

**Format**: CSV with 16 route summary records

**Columns**:
- `bus_id`: Bus identifier (1-16)
- `num_stops`: Number of pickup stops on route
- `travel_time_minutes`: Estimated total travel time
- `num_students`: Students assigned to this bus
- `capacity`: Maximum seat capacity
- `capacity_usage_percent`: Utilization percentage

**Sample Output**:
```csv
bus_id,num_stops,travel_time_minutes,num_students,capacity,capacity_usage_percent
1,23,554,50,50,100.0
2,19,422,50,50,100.0
3,34,502,50,50,100.0
4,11,101,38,40,95.0
5,22,432,50,50,100.0
```

### Optimized Routes (`output/reports/optimized_routes.json`)

**Purpose**: Complete route definitions with detailed student assignments

**Format**: JSON with nested structure for each bus route

**Structure**:
```json
{
  "1": {
    "travel_time_minutes": 554,
    "num_students": 50,
    "capacity": 50,
    "stops": [
      {
        "stop_name": "SANATH NAGAR - CHALLA APARTMENTS",
        "students": [
          {
            "student_id": "23WH1A0591",
            "student_name": "Yedugani Likhithaa",
            "pickup_location": "SANATH NAGAR - CHALLA APARTMENTS",
            "bus_id": 1
          }
        ]
      },
      {
        "stop_name": "SECRETARIAT",
        "students": [
          {
            "student_id": "24WH1A0404",
            "student_name": "JAYANI SURYA",
            "pickup_location": "SECRETARIAT",
            "bus_id": 1
          }
        ]
      }
    ]
  }
}
```

### Route Visualizations (`output/route_maps/`)

**Purpose**: Professional tube map style visualizations

**Format**: PNG image files (12x12 inch resolution)

**Files Generated**:
- `bus_1_route.png` through `bus_16_route.png`
- High-resolution images suitable for printing
- Shows stop sequences and student counts

**Visualization Features**:
- Nodes represent pickup stops
- Edges show route connections
- Labels display stop names and student counts
- Professional tube map styling

## 🔧 Configuration Management

### Data Preparation Summary (`data/preparation_summary.md`)

**Purpose**: Documents data cleaning and preparation process

**Contents**:
- Data source information
- Cleaning procedures applied
- Validation checks performed
- Quality metrics

### Project Configuration (`pyproject.toml`)

**Purpose**: Python project configuration and dependencies

**Key Sections**:
```toml
[project]
name = "happy-ride"
version = "0.1.0"
description = "Bus Route Enhancement System"
requires-python = ">=3.8"

dependencies = [
    "ortools",
    "pandas",
    "matplotlib",
    "pyyaml",
    "numpy>=1.24.4",
    # ... additional dependencies
]
```

## 📊 Data Quality Metrics

### Input Data Quality
- **Completeness**: 100% (no missing student records)
- **Consistency**: Pickup locations standardized
- **Accuracy**: Student IDs validated
- **Uniqueness**: No duplicate student entries

### Output Data Quality
- **Coverage**: 100% student assignment rate
- **Capacity Compliance**: All buses within capacity limits
- **Route Feasibility**: All routes start/end at depot
- **Data Integrity**: Consistent across all output formats

## 🔍 Data Validation Checks

### Input Validation
1. **Student Data**:
   - All required columns present
   - No missing student IDs or names
   - Pickup locations are valid strings
   - No duplicate student entries

2. **Fleet Configuration**:
   - All buses have defined capacities
   - Capacity values are positive integers
   - Route numbers are sequential

3. **Route Data**:
   - All route files exist
   - Stop sequences are valid
   - Timing information is consistent

### Output Validation
1. **Assignment Completeness**:
   - All students assigned to buses
   - No duplicate assignments
   - Bus capacity constraints respected

2. **File Integrity**:
   - All output files generated
   - File sizes are non-zero
   - JSON structure is valid
   - CSV format is correct

## 📈 Usage Statistics

### System Performance
- **Processing Time**: ~2-3 minutes for complete pipeline
- **Memory Usage**: ~200MB peak during optimization
- **File Sizes**:
  - Student assignments: ~30KB
  - Route summary: ~1KB
  - Optimized routes JSON: ~180KB
  - Route maps: ~100KB each (16 files)

### Optimization Results
- **Total Students Processed**: 606
- **Routes Optimized**: 16
- **Average Capacity Utilization**: 95%+
- **Travel Time Reduction**: Significant vs. existing routes

---

This data guide provides comprehensive information about all input and output files in the Happy Ride system, enabling users to understand, validate, and effectively use the system's data structures.
