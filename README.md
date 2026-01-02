# Bus Route Enhancement System

A comprehensive solution for improving college bus routes using advanced algorithms and professional visualizations.

## Problem Statement

BVRITH College needed to improve transportation for students across multiple bus routes. The existing system was inefficient, with poor route planning leading to longer travel times and suboptimal resource utilization.

## Solution

We developed an intelligent bus route enhancement system called **Happy Ride** that:

- **Optimizes bus routes** to minimize total travel time using Google OR-Tools.
- **Assigns all students** to a suitable route, ensuring no student is left behind.
- **Manages bus capacity** to prevent overcrowding.
- **Generates professional visualizations** for easy route analysis.
- **Provides detailed reports** for performance analysis and validation.
- **Achieves significant time savings** on most routes.

## Key Features

### Data Processing & Validation
- Ingests and cleans student data from raw CSV files.
- Loads fleet configuration from a simple YAML file.
- Validates data integrity to ensure student-to-capacity matching and data completeness.
- Creates a unified distance matrix from existing route data for realistic travel time estimation.

### Route Optimization
- Uses Google OR-Tools to solve the Capacitated Vehicle Routing Problem (CVRP).
- Handles real-world constraints like bus capacity and depot location.
- Aims to find the most efficient routes to minimize total travel distance while ensuring all student stops are covered.

### Student Assignment & Reporting
- Assigns each student to an optimized bus route.
- Generates detailed reports in CSV and JSON format, including:
    - `student_assignments.csv`: List of each student and their assigned bus.
    - `route_summary.csv`: High-level statistics for each route (e.g., number of stops, total distance, capacity utilization).
    - `optimized_routes.json`: A detailed breakdown of each route, including stops and the students at each stop.

### Visualization
- Creates "tube map" style visualizations for each optimized route using Matplotlib and NetworkX.
- Each map displays the sequence of stops and the number of students at each stop.

## How It Works

The system is composed of several modules that work together:

1.  **Data Processor**: Loads, cleans, and validates student data, fleet configuration, and existing route information. It prepares the data structures needed for optimization.
2.  **Route Optimizer**: Takes the processed data and uses Google OR-Tools to solve the CVRP, generating a set of optimized routes.
3.  **Student Assigner**: Assigns individual students to the optimized routes based on their pickup locations.
4.  **Visualizer**: Generates a PNG map for each route, showing the stops and student load.
5.  **Reporter**: Creates detailed CSV and JSON reports summarizing the optimization results.
6.  **Validator**: Performs a final check to ensure all constraints are met (e.g., all students assigned, bus capacities not exceeded).

## Quick Start

### Prerequisites
- Python 3.8+
- `uv` package manager

### Installation & Running

1.  **Navigate to the project directory**:
    ```bash
    cd happy_ride
    ```

2.  **Install dependencies**:
    This command will create a virtual environment (`.venv`) and install all necessary packages.
    ```bash
    uv sync
    ```

3.  **Run the complete system**:
    This will execute the entire pipeline from data processing to report generation.
    ```bash
    uv run python -m scripts.main
    ```

4.  **Check the output**:
    - Optimized route maps are saved in `happy_ride/output/route_maps/`.
    - Detailed reports are saved in `happy_ride/output/reports/`.


## Project Structure

```
bus_optimisation/
├── happy_ride/                  # Main enhancement system
│   ├── src/                     # Source code for all modules
│   ├── scripts/main.py          # Main execution script
│   ├── data/                    # Input data (students, fleet config)
│   ├── output/                  # Generated reports and route maps
│   ├── tests/                   # Unit and integration tests
│   └── README.md                # Project-specific README
├── legacy_systems/              # Previous implementations
├── learning_Logs/               # Team learning documentation
├── docs/                        # Project documentation
└── README.md                    # This file
```

## Technology Stack

-   **Python** - Core development language
-   **Google OR-Tools** - Route optimization algorithms
-   **Pandas** & **NumPy** - Data processing and analysis
-   **Matplotlib** & **NetworkX** - Route visualizations
-   **PyYAML** - For configuration files
-   **Flask** - For potential web-based extensions
-   **Pytest** - For testing
-   **uv**, **black**, **flake8** - For environment management and code quality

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
