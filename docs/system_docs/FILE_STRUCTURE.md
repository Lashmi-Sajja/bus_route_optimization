# File Structure and Organization

## 📁 Complete Directory Structure

```
bus_optimisation/
├── 📄 README.md                           # Main project documentation
├── 📄 ARCHITECTURE.md                     # System architecture overview
├── 📄 SYSTEM_OVERVIEW.md                  # Complete system overview (this doc)
├── 📄 FILE_STRUCTURE.md                   # This file
├── 📄 TECHNICAL_DETAILS.md                # Implementation details
├── 📄 USER_GUIDE.md                       # Usage instructions
├── 📄 TODOlist.md                         # Project completion checklist
├── 📄 pyproject.toml                      # Root project configuration
├── 📄 requirements.txt                    # Python dependencies
├── 📄 uv.lock                            # Dependency lock file
├── 📄 .gitignore                         # Git ignore rules
├── 📄 .python-version                    # Python version specification
│
├── 🎯 happy_ride/                         # MAIN ACTIVE SYSTEM
│   ├── 📄 README.md                      # System-specific documentation
│   ├── 📄 pyproject.toml                 # Project configuration
│   ├── 📄 uv.lock                        # Dependency lock
│   ├── 📄 .python-version                # Python version
│   │
│   ├── 📁 src/                           # Core source code
│   │   ├── 📄 __init__.py                # Package initialization
│   │   ├── 📄 data_processor.py          # Data loading & validation
│   │   ├── 📄 route_optimizer.py         # CVRP optimization engine
│   │   ├── 📄 route_optimizer_improved.py # Enhanced optimizer
│   │   ├── 📄 student_assigner.py        # Student assignment logic
│   │   ├── 📄 visualizer.py              # Tube map generation
│   │   ├── 📄 reporter.py                # Report generation
│   │   ├── 📄 validator.py               # System validation
│   │   └── 📄 data_preparation.py        # Data preprocessing utilities
│   │
│   ├── 📁 scripts/                       # Execution scripts
│   │   ├── 📄 main.py                    # Main execution script
│   │   ├── 📄 generate_sample_data.py    # Sample data generator
│   │   └── 📄 validate_system.py         # System validation script
│   │
│   ├── 📁 data/                          # Input data files
│   │   ├── 📄 students.csv               # Original student data
│   │   ├── 📄 cleaned_students.csv       # Processed student data
│   │   ├── 📄 fleet_config.yaml          # Bus fleet configuration
│   │   ├── 📄 preparation_summary.md     # Data preparation notes
│   │   └── 📁 routes/                    # Existing route data
│   │       ├── 📄 Route 1.csv            # Individual route files
│   │       ├── 📄 Route 2.csv            # ...
│   │       └── 📄 Route 16.csv           # (16 route files total)
│   │
│   ├── 📁 output/                        # Generated outputs
│   │   ├── 📄 happy_ride.log             # System log file
│   │   ├── 📁 reports/                   # Generated reports
│   │   │   ├── 📄 student_assignments.csv # Student-bus mappings
│   │   │   ├── 📄 route_summary.csv      # Route performance metrics
│   │   │   └── 📄 optimized_routes.json  # Complete route definitions
│   │   └── 📁 route_maps/                # Route visualizations
│   │       ├── 📄 bus_1_route.png        # Individual route maps
│   │       ├── 📄 bus_2_route.png        # ...
│   │       └── 📄 bus_16_route.png       # (16 map files)
│   │
│   ├── 📁 tests/                         # Unit and integration tests
│   │   ├── 📄 __init__.py                # Test package init
│   │   ├── 📄 test_data_processor.py     # Data processor tests
│   │   ├── 📄 test_route_optimizer.py    # Optimizer tests
│   │   ├── 📄 test_student_assigner.py   # Assignment tests
│   │   ├── 📄 test_visualizer.py         # Visualization tests
│   │   ├── 📄 test_reporter.py           # Reporter tests
│   │   └── 📄 test_integration.py        # Integration tests
│   │
│   ├── 📁 docs/                          # System documentation
│   │   ├── 📄 user_guide.md              # User guide
│   │   └── 📄 technical_specs.md         # Technical specifications
│   │
│   ├── 📁 .venv/                         # Virtual environment
│   ├── 📄 test_data_processor.py         # Root level test file
│   └── 📄 test_route_optimizer.py        # Root level test file
│
├── 📦 legacy_systems/                     # Previous implementations
│   ├── 📁 bus_route_optimizer_new/       # Previous main system
│   │   ├── 📄 README.md                  # System documentation
│   │   ├── 📄 PROJECT_DOCUMENTATION.md   # Detailed project docs
│   │   ├── 📄 VISUALIZATION_GUIDE.md     # Visualization guide
│   │   ├── 📄 pyproject.toml             # Project config
│   │   ├── 📁 src/bus_optimizer/         # Source code
│   │   ├── 📁 data/                      # Data files
│   │   └── 📄 [50+ Python files]        # Implementation files
│   │
│   └── 📁 BRO/                           # Original Bus Route Optimizer
│       ├── 📄 README.md                  # System documentation
│       ├── 📄 main.py                    # Main execution
│       ├── 📄 data.json                  # Data file
│       ├── 📁 solver/                    # Solver components
│       ├── 📁 data/                      # Data files
│       ├── 📁 docs/                      # Documentation
│       ├── 📁 output/                    # Output utilities
│       └── 📁 Bvrith_Bus_Graph/          # Graph visualization
│
├── 📚 learning_Logs/                      # Team learning documentation
│   ├── 📄 learnings.md                   # General learnings
│   ├── 📁 Avanti/                        # Algorithm implementation
│   ├── 📁 Durga/                         # Data processing
│   ├── 📁 Pavani/                        # MILP design
│   ├── 📁 Trupti/                        # Project leadership
│   ├── 📁 Ayushi/                        # Data foundation
│   ├── 📁 Harini/                        # Algorithm research
│   └── 📁 Lakshmi/                       # Advanced algorithms
│
└── 📖 docs/                              # Project documentation
    ├── 📄 GENERIC_SYSTEM_SPECIFICATIONS.md # System specifications
    ├── 📄 Project_requirements.md        # Project requirements
    ├── 📄 constraints.md                 # System constraints
    └── 📄 technical_overview.md          # Technical overview
```

## 🎯 Key File Categories

### Core System Files (happy_ride/)
- **Source Code**: All implementation in `src/` directory
- **Entry Point**: `scripts/main.py` - main execution script
- **Configuration**: `pyproject.toml`, `fleet_config.yaml`
- **Data**: Input files in `data/`, outputs in `output/`

### Data Files
- **Input**: `cleaned_students.csv` (606 students), `fleet_config.yaml` (16 buses)
- **Routes**: 16 individual route CSV files with stop sequences
- **Output**: Student assignments, route summaries, optimized routes JSON

### Generated Outputs
- **Reports**: 3 files (CSV and JSON formats)
- **Visualizations**: 16 PNG route maps (tube map style)
- **Logs**: System execution logs

### Documentation Files
- **System Docs**: README, ARCHITECTURE, technical guides
- **User Docs**: User guide, technical specifications
- **Learning Logs**: Individual team member contributions

### Legacy Systems
- **bus_route_optimizer_new**: 50+ files, previous main implementation
- **BRO**: Original system with solver components
- **Learning Logs**: Team development history and experiments

## 📊 File Statistics

| Category | Count | Description |
|----------|-------|-------------|
| Python Files | 100+ | Core implementation and legacy systems |
| Data Files | 20+ | Student data, fleet config, route definitions |
| Documentation | 30+ | README files, guides, specifications |
| Output Files | 20+ | Generated reports and visualizations |
| Test Files | 10+ | Unit and integration tests |
| Config Files | 5+ | Project configuration and dependencies |

## 🔍 Important File Locations

### For Users
- **Main Script**: `happy_ride/scripts/main.py`
- **Configuration**: `happy_ride/data/fleet_config.yaml`
- **Results**: `happy_ride/output/reports/` and `happy_ride/output/route_maps/`

### For Developers
- **Core Logic**: `happy_ride/src/` directory
- **Tests**: `happy_ride/tests/` directory
- **Dependencies**: `happy_ride/pyproject.toml`

### For Documentation
- **System Overview**: `SYSTEM_OVERVIEW.md`
- **Technical Details**: `TECHNICAL_DETAILS.md`
- **User Guide**: `USER_GUIDE.md`

---

This file structure represents a well-organized, production-ready system with clear separation of concerns, comprehensive documentation, and preserved development history.
