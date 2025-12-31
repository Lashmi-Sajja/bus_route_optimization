# Bus Route Optimization System - Directory Architecture

## Current Active Structure

```
bus_optimisation/
├── 📁 bus_route_optimizer_new/          # 🎯 MAIN WORKING SYSTEM
│   ├── 📁 data/                         # Core data files
│   │   ├── student_data.csv             # Student information
│   │   ├── locations_with_coords.csv    # Stop coordinates
│   │   ├── travel_matrix.json           # Travel time matrix
│   │   ├── optimized_existing_routes.json
│   │   └── final_model_data.json
│   ├── 📁 src/bus_optimizer/            # Core optimization engine
│   │   ├── main.py                      # Main entry point
│   │   ├── vrp_solver.py               # VRP algorithm
│   │   ├── data_loader.py              # Data processing
│   │   └── report_generator.py         # Output generation
│   ├── 🎯 Entry Points:
│   │   ├── run.py                      # Simple runner
│   │   ├── run_complete_system.py      # Full system
│   │   └── route_menu.py               # Interactive menu
│   ├── 🎨 Visualization Tools:
│   │   ├── all_routes_tube_maps.py     # Generate all maps
│   │   ├── tube_map_generator.py       # Tube map creator
│   │   ├── enhanced_route_visualizer.py
│   │   └── interactive_route_visualizer.py
│   ├── 🔧 Optimization Modules:
│   │   ├── cvrp_wrapper.py             # CVRP implementation
│   │   ├── master_solver.py            # Master optimization
│   │   ├── hybrid_optimizer.py         # Hybrid approach
│   │   └── full_coverage_cvrp.py       # Full coverage solver
│   ├── 📊 Analysis & Reports:
│   │   ├── generate_detailed_report.py
│   │   ├── verify_student_assignments.py
│   │   └── detailed_optimization_report.txt
│   ├── 📋 Configuration:
│   │   ├── pyproject.toml              # Project config
│   │   ├── uv.lock                     # Dependencies
│   │   └── README.md                   # System documentation
│   └── 📈 Output Files:
│       ├── optimization_results.json   # Main results
│       ├── detailed_route_output.csv   # Detailed routes
│       └── route_summary.csv           # Summary data
│
├── 📁 legacy_systems/                   # 📦 ORGANIZED LEGACY CODE
│   ├── 📁 BRO/                         # Bus Route Optimizer (old)
│   ├── 📁 Busbrain/                    # Alternative implementation
│   ├── 📁 OR_Tools/                    # OR-Tools experiments
│   ├── 📁 streamlit_dashboard/         # Web dashboard
│   └── 📁 visualization/               # Visualization tools
│
├── 📁 learning_Logs/                    # 📚 TEAM DOCUMENTATION
│   ├── 📁 Avanti/                      # Algorithm implementation
│   ├── 📁 Durga/                       # Data processing
│   ├── 📁 Pavani/                      # MILP design
│   ├── 📁 Trupti/                      # Project leadership
│   ├── 📁 Ayushi/                      # Data foundation
│   ├── 📁 Harini/                      # Algorithm research
│   ├── 📁 Lakshmi/                     # Advanced algorithms
│   └── learnings.md                    # Consolidated learnings
│
├── 📁 docs/                            # 📖 PROJECT DOCUMENTATION
│   ├── GENERIC_SYSTEM_SPECIFICATIONS.md
│   ├── optimization_analysis.md
│   └── roadmap.md
│
├── 📁 archived_files/                  # 🗄️ ARCHIVED UNUSED FILES
│   ├── 📁 root_level_unused/           # Old root files
│   ├── 📁 duplicate_legacy_directories/ # Old implementations
│   ├── 📁 virtual_environments/        # Old Python envs
│   ├── 📁 keep_directory/              # Previously archived
│   ├── 📁 temporary_status_files/      # Status tracking
│   ├── 📁 bus_route_optimizer_new_unused/ # Unused from main
│   └── README.md                       # Archive documentation
│
├── 📄 README.md                        # 🏠 MAIN PROJECT README
├── 📄 requirements.txt                 # 📦 Dependencies
├── 📄 .gitignore                       # 🚫 Git ignore rules
└── 📁 .git/                           # 🔄 Git repository
```

## System Flow

### 1. **Main Working System** (`bus_route_optimizer_new/`)
- **Primary Entry**: `run.py` or `run_complete_system.py`
- **Core Engine**: `src/bus_optimizer/main.py`
- **Data Processing**: `data/` directory with all required datasets
- **Visualization**: Multiple tube map generators and visualizers
- **Output**: JSON results and CSV reports

### 2. **Legacy Systems** (`legacy_systems/`)
- **BRO**: Original Bus Route Optimizer implementation
- **Busbrain**: Alternative optimization approach
- **OR_Tools**: Direct OR-Tools experiments
- **Streamlit Dashboard**: Web interface prototype
- **Visualization**: Standalone visualization tools

### 3. **Documentation & Learning** 
- **Team Logs**: Individual member contributions and learnings
- **Project Docs**: System specifications and analysis
- **Archive**: Organized unused files for reference

## Key Features

### ✅ **Active Components**
- CVRP-based route optimization
- Professional tube map visualizations
- Interactive route selection
- Comprehensive reporting
- Student assignment verification

### 📦 **Archived Components**
- Multiple algorithm implementations
- Experimental visualizations
- Development iterations
- Status tracking files

## Usage Patterns

### **Quick Start**
```bash
cd bus_route_optimizer_new
python run.py                    # Simple optimization
python route_menu.py            # Interactive menu
python all_routes_tube_maps.py  # Generate visualizations
```

### **Full System**
```bash
cd bus_route_optimizer_new
python run_complete_system.py   # Complete workflow
```

### **Legacy Exploration**
```bash
cd legacy_systems/BRO          # Explore original implementation
cd legacy_systems/streamlit_dashboard  # Web interface
```

## Architecture Benefits

1. **Clear Separation**: Active vs. legacy vs. archived code
2. **Organized History**: All development iterations preserved
3. **Easy Navigation**: Logical directory structure
4. **Comprehensive Documentation**: Team learnings and specifications
5. **Scalable Structure**: Easy to add new components

---
*Generated: December 31, 2025*
