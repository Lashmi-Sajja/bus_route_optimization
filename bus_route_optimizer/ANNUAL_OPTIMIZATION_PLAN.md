# Annual Bus Route Optimization - Implementation Plan

## **Core Design Principles**
- **Data-driven**: Student data as primary variable input
- **Modular**: Separate data loading from optimization logic
- **Minimal changes**: Update data files, run system
- **Validation**: Ensure data integrity before optimization

## **Implementation Structure**

### **1. Data Layer (Configurable)**
```
data/
├── students_2024.csv          # Current year student data
├── students_2025.csv          # Next year student data  
├── locations_master.csv       # Fixed: All possible stops
├── travel_matrix.json         # Fixed: Pre-computed travel times
└── bus_capacities.json        # Semi-fixed: Fleet configuration
```

### **2. Configuration Module**
```python
# config.py
CURRENT_YEAR = "2025"
STUDENT_DATA_FILE = f"data/students_{CURRENT_YEAR}.csv"
MAX_ROUTE_TIME = 90  # minutes
TARGET_CAPACITY_UTILIZATION = 0.85
```

### **3. Modular Components**

**A. Data Validator**
```python
def validate_student_data(file_path):
    """Validate new student data format and stops"""
    # Check required columns: student_id, halt_name
    # Verify all halts exist in locations_master.csv
    # Report data quality issues
```

**B. Demand Calculator** 
```python
def calculate_stop_demands(student_file):
    """Generate demand per stop from student data"""
    # Group students by halt_name
    # Handle name variations/aliases
    # Return {stop_name: student_count}
```

**C. Route Optimizer (Unchanged)**
```python
def optimize_routes(stops, demands, travel_matrix, capacities):
    """Core VRP solver - no changes needed"""
    # Uses OR-Tools CVRP
    # Input-agnostic optimization
```

### **4. Annual Update Workflow**

**Step 1: Data Preparation**
```bash
# Copy new student data
cp new_student_registrations.csv data/students_2025.csv

# Update configuration
sed -i 's/2024/2025/g' config.py
```

**Step 2: Validation**
```bash
python validate_data.py --year 2025
# Outputs: data quality report, missing stops, format issues
```

**Step 3: Optimization**
```bash
python run_annual_optimization.py
# Reads config, loads current year data, optimizes, outputs results
```

### **5. Key Files to Create**

**A. Annual Runner Script**
```python
# run_annual_optimization.py
from config import CURRENT_YEAR, STUDENT_DATA_FILE
from data_validator import validate_student_data
from demand_calculator import calculate_stop_demands
from display_with_time import display_results

def main():
    print(f"🚌 Annual Bus Route Optimization - {CURRENT_YEAR}")
    
    # 1. Validate data
    validate_student_data(STUDENT_DATA_FILE)
    
    # 2. Calculate demands
    demands = calculate_stop_demands(STUDENT_DATA_FILE)
    
    # 3. Run optimization (existing logic)
    solution = run_optimization(demands)
    
    # 4. Display results
    display_results(solution)
```

**B. Data Format Standardizer**
```python
# standardize_data.py
def standardize_student_data(input_file, output_file):
    """Convert various input formats to standard format"""
    # Handle Excel, CSV, different column names
    # Standardize stop names using aliases
    # Output: student_id, halt_name, grade, route_preference
```

### **6. Minimal Change Requirements**

**What Changes Annually:**
- `data/students_YYYY.csv` - New student registrations
- `config.py` - Update year variable

**What Stays Fixed:**
- All optimization logic
- Travel matrix (unless new stops added)
- Display formatting
- Validation rules

**What May Change Occasionally:**
- Bus fleet capacity (`bus_capacities.json`)
- New stops (add to `locations_master.csv` and regenerate travel matrix)

### **7. Execution Commands**

**Annual Process:**
```bash
# 1. Update data
python standardize_data.py raw_students_2025.xlsx data/students_2025.csv

# 2. Validate
python validate_data.py

# 3. Optimize  
python run_annual_optimization.py

# 4. Review results
python display_with_time.py
```

**One-time setup per year: 2 minutes**
**Optimization runtime: 5-10 minutes**
**Total annual effort: < 15 minutes**

This design ensures the system remains maintainable with minimal technical intervention each year while handling varying student populations efficiently.

## **Implementation Status** ✅

The following files have been implemented:

### **Core System Files:**
- ✅ `config.py` - Configuration management
- ✅ `data_validator.py` - Data validation module  
- ✅ `demand_calculator.py` - Stop demand calculation
- ✅ `run_annual_optimization.py` - Main annual runner
- ✅ `standardize_data.py` - Input format converter
- ✅ `setup_new_year.py` - New year setup utility

### **Usage Examples:**

**Setup new academic year:**
```bash
python setup_new_year.py 2025
```

**Standardize student data:**
```bash
python standardize_data.py raw_students.xlsx data/students_2025.csv
```

**Run annual optimization:**
```bash
python run_annual_optimization.py
```

**View results:**
```bash
python display_with_time.py
```

### **File Structure:**
```
bus_route_optimizer/
├── config.py                    # ✅ Year configuration
├── data_validator.py            # ✅ Data validation
├── demand_calculator.py         # ✅ Demand calculation  
├── run_annual_optimization.py   # ✅ Main runner
├── standardize_data.py          # ✅ Format converter
├── setup_new_year.py           # ✅ Year setup
├── display_with_time.py         # ✅ Results display
└── data/
    ├── students_2024.csv        # Current year data
    ├── students_2025.csv        # Next year data
    └── locations_with_coords.csv # Fixed locations
```

**System is ready for production use! 🚀**
