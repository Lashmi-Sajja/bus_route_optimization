# Happy Ride - Bus Route Enhancement System

## Project Overview
The Happy Ride system is designed to optimize bus routes for student transportation, aiming to create efficient and feasible routes while ensuring all students are assigned to a bus. It leverages Google OR-Tools for Capacitated Vehicle Routing Problem (CVRP) solving, processes student and fleet data, generates route visualizations, and provides detailed reports.

## Setup

### Prerequisites
- Python 3.8+
- `uv` package manager (recommended for dependency management)

### Installation
1.  Navigate to the `happy_ride` directory:
    ```bash
    cd happy_ride
    ```
2.  Install dependencies using `uv`:
    ```bash
    uv add numpy ortools pandas flask flask-cors matplotlib networkx folium fonttools pillow kiwisolver pytest black flake8 pyyaml
    ```
    This command will create a virtual environment (`.venv`) and install all necessary packages.

## How to Run

To run the full bus route optimization process, execute the `main.py` script from within the `happy_ride` directory using `uv`:

```bash
uv run python3 -m scripts.main
```
The script will perform data loading, route optimization, student assignment, visualization generation, report generation, and finally, system validation. Progress and results will be logged to the console.

## Input Data

The system relies on the following input files, located in the `happy_ride/data/` directory:

-   `cleaned_students.csv`: Contains student information, including 'student_id', 'student_name', and 'pickup_location' for 164 unique student pickup locations.
-   `fleet_config.yaml`: Defines the bus fleet, including the number of buses and the 'seat_capacity' for each.
-   `routes/`: A directory containing existing route information (e.g., `Route 1.csv`), used to help create the distance matrix.

## Stop Information

The system operates with a total of **203 unique stops**:
- **164 student pickup locations** where students need to be collected
- **1 college campus** (final destination)
- **38 intermediate waypoints** used in existing routes but without student pickups (including starting points, transit hubs, and landmarks)

These 38 intermediate stops serve as route waypoints and are documented in `data/route_only_stops.csv` with their respective route assignments and stop types (Starting Point, Intermediate Stop, or Ending Point).

## Output Files

Upon successful execution, the system generates the following outputs in the `happy_ride/output/` directory:

### `output/route_maps/`
Contains PNG image files for each optimized bus route (e.g., `bus_0_route.png`). These visualizations provide a "tube map" style representation of each route, displaying stop names and the number of students at each stop.

### `output/reports/`
Contains detailed reports in CSV and JSON formats:
-   `student_assignments.csv`: A CSV file listing every student and their assigned bus ID.
-   `route_summary.csv`: A CSV file summarizing each bus route, including bus ID, number of stops, total distance, number of students, capacity, and capacity utilization percentage.
-   `optimized_routes.json`: A JSON file providing a comprehensive breakdown of each optimized route, including stops and the students assigned to each stop.