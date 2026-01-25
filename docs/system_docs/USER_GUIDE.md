# User Guide - Happy Ride Bus Route Enhancement System

## 🚀 Quick Start Guide

### Prerequisites
- **Python 3.8 or higher** installed on your system
- **uv package manager** (recommended) or pip
- **Git** (for cloning the repository)

### Installation Steps

1. **Navigate to the project directory**:
   ```bash
   cd happy_ride
   ```

2. **Install dependencies using uv** (recommended):
   ```bash
   uv sync
   ```
   
   Or using pip:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the complete system**:
   ```bash
   uv run python -m scripts.main
   ```
   
   Or with regular Python:
   ```bash
   python -m scripts.main
   ```

## 📊 Input Data Requirements

### Student Data File (`data/cleaned_students.csv`)
**Format**: CSV file with the following columns:
- `student_id`: Unique identifier (e.g., "23WH1A0522")
- `student_name`: Full student name
- `pickup_location`: Pickup stop name

**Example**:
```csv
student_id,student_name,pickup_location
23WH1A0522,GUNAGANURU SIRISHA,KALIMANDIR
23WH1A0543,KHAJA PARINAYA SRI,CALAVARY TEMPLE
```

### Fleet Configuration (`data/fleet_config.yaml`)
**Format**: YAML file defining bus fleet:
```yaml
buses:
  - route: 1
    seat_capacity: 50
  - route: 2
    seat_capacity: 50
```

### Route Data (`data/routes/`)
- Individual CSV files for each existing route
- Format: `Route X.csv` where X is the route number
- Contains stop sequences and timing information

## 🎯 System Execution

### Running the System

Execute the main script to run the complete optimization pipeline:

```bash
cd happy_ride
uv run python -m scripts.main
```

### Expected Output During Execution

```
🚌 Happy Ride - Bus Route Enhancement System
[1/6] Loading and processing data...
✅ Data loaded successfully!
   - Total students: 606
   - Unique pickup stops: 165
   - Total buses: 16

[2/6] Optimizing routes...
Starting route optimization...
Problem size: 165 stops, 16 buses
✅ Optimization successful!
Total travel time: 3847 minutes
Total students: 606

[3/6] Assigning students to routes...
✅ Students assigned successfully!

[4/6] Generating route visualizations...
Generating route maps in 'output/route_maps'...
   - Saved map for Bus 1 to output/route_maps/bus_1_route.png

[5/6] Generating reports...
Generating reports in 'output/reports'...
   - Saved student assignments to output/reports/student_assignments.csv
   - Saved route summary to output/reports/route_summary.csv
   - Saved optimized routes JSON to output/reports/optimized_routes.json

[6/6] Performing system validation...
✅ All students verified as assigned.
✅ Capacity constraints respected for all buses.
✅ Route logical sequencing validated.
✅ Output file integrity validated.

✨ Optimization process complete and validated successfully! ✨
```

## 📁 Output Files

### Generated Reports (`output/reports/`)

#### 1. Student Assignments (`student_assignments.csv`)
**Purpose**: Individual student-to-bus mappings
**Format**:
```csv
student_id,student_name,pickup_location,bus_id
23WH1A0591,Yedugani Likhithaa,SANATH NAGAR - CHALLA APARTMENTS,1
24WH1A0404,JAYANI SURYA,SECRETARIAT,1
```

#### 2. Route Summary (`route_summary.csv`)
**Purpose**: Performance metrics for each bus route
**Format**:
```csv
bus_id,num_stops,travel_time_minutes,num_students,capacity,capacity_usage_percent
1,23,554,50,50,100.0
2,19,422,50,50,100.0
```

#### 3. Optimized Routes (`optimized_routes.json`)
**Purpose**: Complete route definitions with student details
**Format**:
```json
{
  "1": {
    "travel_time_minutes": 554,
    "num_students": 50,
    "capacity": 50,
    "stops": [
      {
        "stop_name": "KALIMANDIR",
        "students": [
          {
            "student_id": "23WH1A0522",
            "student_name": "GUNAGANURU SIRISHA",
            "pickup_location": "KALIMANDIR",
            "bus_id": 1
          }
        ]
      }
    ]
  }
}
```

### Route Visualizations (`output/route_maps/`)

Professional tube map style PNG files for each bus route:
- `bus_1_route.png` through `bus_16_route.png`
- Shows stop sequences and student counts
- High-resolution images suitable for printing

## 🔧 Configuration Options

### Modifying Fleet Configuration

Edit `data/fleet_config.yaml` to change:
- Number of buses
- Seat capacity per bus
- Route assignments

### Updating Student Data

Replace `data/cleaned_students.csv` with your data:
1. Ensure CSV format matches required columns
2. Verify pickup location names are consistent
3. Check for duplicate student IDs

### Adding New Routes

Add route files to `data/routes/`:
1. Create `Route X.csv` files
2. Include stop sequences
3. Update fleet configuration accordingly

## 📊 Understanding the Results

### Route Summary Metrics

- **num_stops**: Number of pickup locations on the route
- **travel_time_minutes**: Estimated total travel time
- **num_students**: Students assigned to this bus
- **capacity**: Maximum seat capacity
- **capacity_usage_percent**: Utilization percentage

### Route Maps Interpretation

- **Nodes**: Pickup stops (circles)
- **Edges**: Route connections (lines)
- **Labels**: Stop names with student counts
- **Layout**: Spring layout for optimal visualization

## ⚠️ Troubleshooting

### Common Issues

#### 1. "No solution found" Error
**Cause**: Infeasible problem (too many students, insufficient capacity)
**Solution**: 
- Check total student count vs. total bus capacity
- Verify fleet configuration
- Review student data for errors

#### 2. Missing Output Files
**Cause**: Insufficient permissions or disk space
**Solution**:
- Check write permissions in output directory
- Ensure sufficient disk space
- Verify directory structure exists

#### 3. Data Validation Errors
**Cause**: Invalid or incomplete input data
**Solution**:
- Check CSV file format
- Verify all required columns exist
- Remove duplicate entries
- Validate pickup location names

#### 4. Import Errors
**Cause**: Missing dependencies
**Solution**:
```bash
uv sync  # Reinstall dependencies
```

### Getting Help

1. **Check the logs**: Review console output for error messages
2. **Validate input data**: Ensure CSV and YAML files are properly formatted
3. **Verify installation**: Confirm all dependencies are installed
4. **Check file permissions**: Ensure write access to output directories

## 🔄 Advanced Usage

### Running Individual Components

You can run individual system components for testing:

```python
from src.data_processor import DataProcessor
from src.route_optimizer import RouteOptimizer

# Load data only
processor = DataProcessor()
data = processor.create_optimization_data()
print(processor.get_summary_stats())

# Run optimization only
optimizer = RouteOptimizer(data)
solution = optimizer.optimize_routes()
```

### Customizing Output Locations

Modify output directories in the main script:

```python
visualizer = Visualizer(optimization_data, optimized_solution, 
                       output_dir="custom/path/maps")
reporter = Reporter(optimization_data, optimized_solution, assignments,
                   output_dir="custom/path/reports")
```

### Performance Tuning

For larger datasets, adjust OR-Tools parameters:

```python
# In route_optimizer.py
search_parameters.time_limit.FromSeconds(120)  # Increase time limit
```

## 📈 Best Practices

### Data Preparation
1. **Clean student data** before processing
2. **Verify pickup locations** are consistent
3. **Check capacity constraints** before optimization
4. **Backup original data** before modifications

### System Usage
1. **Run complete pipeline** for production use
2. **Validate outputs** after each run
3. **Review route maps** for logical sequences
4. **Monitor capacity utilization** for efficiency

### Maintenance
1. **Update dependencies** regularly
2. **Test with sample data** before production runs
3. **Archive outputs** with timestamps
4. **Document configuration changes**

---

This user guide provides comprehensive instructions for successfully using the Happy Ride Bus Route Enhancement System. For technical details, refer to `TECHNICAL_DETAILS.md`.
