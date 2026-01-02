# Happy Ride - Bus Route Enhancement System Architecture

## Current Project Structure

```
bus_optimisation/
├── 📁 happy_ride/                       # 🎯 MAIN ACTIVE SYSTEM
│   ├── 📁 src/                         # Core source code
│   │   ├── data_processor.py           # Data loading & validation
│   │   ├── route_optimizer.py          # CVRP optimization engine
│   │   ├── student_assigner.py         # Student assignment logic
│   │   ├── visualizer.py               # Tube map generation
│   │   ├── reporter.py                 # Report generation
│   │   └── validator.py                # System validation
│   ├── 📁 scripts/                     # Entry point scripts
│   │   └── main.py                     # Main execution script
│   ├── 📁 data/                        # Input data files
│   │   ├── cleaned_students.csv        # Student information
│   │   ├── fleet_config.yaml           # Bus fleet configuration
│   │   └── routes/                     # Existing route data
│   ├── 📁 output/                      # Generated outputs
│   │   ├── route_maps/                 # PNG visualizations
│   │   └── reports/                    # CSV and JSON reports
│   ├── 📁 tests/                       # Unit and integration tests
│   ├── pyproject.toml                  # Project configuration
│   └── README.md                       # System documentation
│
├── 📁 legacy_systems/                   # 📦 PREVIOUS IMPLEMENTATIONS
│   ├── 📁 bus_route_optimizer_new/     # Previous main system
│   ├── 📁 BRO/                         # Original Bus Route Optimizer
│   ├── 📁 Busbrain/                    # Alternative implementation
│   ├── 📁 OR_Tools/                    # OR-Tools experiments
│   ├── 📁 streamlit_dashboard/         # Web dashboard prototype
│   └── 📁 visualization/               # Standalone visualization tools
│
├── 📁 learning_Logs/                    # 📚 TEAM DOCUMENTATION
│   ├── 📁 Avanti/                      # Algorithm implementation
│   ├── 📁 Durga/                       # Data processing
│   ├── 📁 Pavani/                      # MILP design
│   ├── 📁 Trupti/                      # Project leadership
│   ├── 📁 Ayushi/                      # Data foundation
│   ├── 📁 Harini/                      # Algorithm research
│   └── 📁 Lakshmi/                     # Advanced algorithms
│
├── 📁 docs/                            # 📖 PROJECT DOCUMENTATION
│   ├── GENERIC_SYSTEM_SPECIFICATIONS.md
│   ├── optimization_analysis.md
│   └── roadmap.md
│
├── 📄 README.md                        # 🏠 MAIN PROJECT README
├── 📄 ARCHITECTURE.md                  # 🏗️ THIS FILE
├── 📄 TODOlist.md                      # ✅ PROJECT CHECKLIST
├── 📄 main.py                          # Root entry point
├── 📄 pyproject.toml                   # Root project config
├── 📄 requirements.txt                 # Dependencies
└── 📄 uv.lock                         # Dependency lock file
```

## System Flow

### 1. **Main Active System** (`happy_ride/`)
- **Primary Entry**: `uv run python -m scripts.main`
- **Core Engine**: Modular architecture with separate processors
- **Data Processing**: `data/` directory with student and fleet data
- **Visualization**: Professional tube map generation
- **Output**: Comprehensive reports and route visualizations

### 2. **Legacy Systems** (`legacy_systems/`)
- **bus_route_optimizer_new**: Previous main implementation
- **BRO**: Original Bus Route Optimizer implementation
- **Busbrain**: Alternative optimization approach
- **OR_Tools**: Direct OR-Tools experiments
- **Streamlit Dashboard**: Web interface prototype
- **Visualization**: Standalone visualization tools

### 3. **Documentation & Learning** 
- **Team Logs**: Individual member contributions and learnings
- **Project Docs**: System specifications and analysis
- **Root Documentation**: README, ARCHITECTURE, TODO files

## Key Features

### ✅ **Active Components (Happy Ride)**
- CVRP-based route optimization using Google OR-Tools
- Professional tube map visualizations
- Comprehensive student assignment system
- Detailed CSV and JSON reporting
- System validation and constraint checking

### 📦 **Legacy Components**
- Multiple algorithm implementations
- Experimental visualizations
- Development iterations
- Interactive menu systems

## Usage Patterns

### **Main System (Recommended)**
```bash
cd happy_ride
uv sync                          # Install dependencies
uv run python -m scripts.main   # Run complete system
```

### **Legacy System Exploration**
```bash
cd legacy_systems/bus_route_optimizer_new
python run.py                    # Simple optimization
python route_menu.py            # Interactive menu
```

## Architecture Benefits

1. **Clear Separation**: Active (happy_ride) vs. legacy vs. documentation
2. **Organized History**: All development iterations preserved in legacy_systems
3. **Easy Navigation**: Logical directory structure with clear main system
4. **Comprehensive Documentation**: Team learnings and specifications
5. **Scalable Structure**: Modular happy_ride system for easy enhancement

---
*Updated: January 2, 2026*
