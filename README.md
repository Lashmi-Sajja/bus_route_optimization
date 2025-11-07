# Bus Route Enhancement System

A comprehensive solution for improving college bus routes using advanced algorithms and professional visualizations.

## Problem Statement

BVRITH College needed to improve transportation for students across multiple bus routes. The existing system was inefficient, with poor route planning leading to longer travel times and suboptimal resource utilization.

## Solution

We developed an intelligent bus route enhancement system that:

- **Improves bus routes** to minimize total travel time
- **Serves all students** with proper capacity management
- **Generates professional tube map visualizations** for easy route analysis
- **Provides detailed performance comparisons** between original and enhanced routes
- **Achieves significant time savings** on most routes

## Key Features

### Route Enhancement
- Uses Google OR-Tools for Capacitated Vehicle Routing Problem (CVRP)
- Handles real-world constraints like bus capacity and route feasibility
- Focuses on minimum travel time while ensuring complete student coverage

### Professional Visualizations
- London Underground-style tube maps for all routes
- Interactive route selection system
- Before/after comparison displays with time savings
- High-resolution exports for documentation

### Performance Results
- **Route improvements** with significant time savings
- **High capacity utilization** across all routes
- **Complete student coverage** with efficient assignments

## How It Works

- **Input Data**: Student locations and bus stop information
- **Enhancement Engine**: CVRP algorithm finds improved routes
- **Route Assignment**: Students assigned to most efficient routes
- **Visualization**: Professional tube maps generated for analysis
- **Performance Analysis**: Detailed reports show improvements

## Quick Start

```bash
# Navigate to the main system
cd bus_route_optimizer_new

# Run the complete enhancement system
python run_complete_system.py

# View individual route visualizations
python route_menu.py

# Generate all tube maps
python all_routes_tube_maps.py
```

## Project Structure

```
bus_optimisation/
├── bus_route_optimizer_new/     # Main enhancement system
├── legacy_systems/              # Previous implementations
├── learning_Logs/               # Team learning documentation
├── docs/                        # Project documentation
└── README.md                    # This file
```

## Technology Stack

- **Python** - Core development language
- **Google OR-Tools** - Route enhancement algorithms
- **Matplotlib** - Professional visualizations
- **Pandas** - Data processing and analysis
- **JSON/CSV** - Data storage and configuration

## Team Members

**BVRITH College CSE Team:**

- **Trupti** - Project Lead & System Architecture
- **Avanti** - Algorithm Implementation & Route Enhancement
- **Durga** - Data Processing & Validation
- **Pavani** - Route Analysis & MILP Design
- **Ayushi** - Data Foundation & Testing
- **Harini** - Algorithm Research & Development
- **Lakshmi** - Advanced Algorithms & Simulated Annealing

## Project Timeline

**Duration:** August - October

- **Initial Phase**: Problem analysis and algorithm research
- **Development Phase**: Graph implementation and data processing
- **Core Phase**: Enhancement system development
- **Visualization Phase**: Tube map generation and interface design
- **Final Phase**: Testing, validation, and documentation

## Results & Impact

### Immediate Benefits
- **Reduced travel time** for students and buses
- **Better resource utilization** with high average capacity
- **Clear visual documentation** for route planning decisions
- **Scalable system** for future route adjustments

### Learning Outcomes
- Advanced route enhancement algorithm implementation
- Professional data visualization techniques
- Large-scale data processing and validation
- System integration and user interface design
- Project management and team collaboration

## Future Enhancements

- Real-time route adjustments based on daily attendance
- Mobile/web interface for easier access
- GPS integration for live tracking
- Weather-based route planning
- Machine learning for demand prediction

## Documentation

- **Project Documentation** - Comprehensive project details
- **Visualization Guide** - User guide for visualizations
- **System Specifications** - Technical specifications

## License

This project was developed for BVRITH College transportation enhancement purposes.

---

**Institution:** BVRITH College
