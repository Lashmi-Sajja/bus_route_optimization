"""Configuration for annual bus route optimization"""

CURRENT_YEAR = "2024"
STUDENT_DATA_FILE = f"data/students_{CURRENT_YEAR}.csv"
LOCATIONS_FILE = "data/locations_with_coords.csv"
TRAVEL_MATRIX_FILE = "travel_matrix.json"
BUS_CAPACITIES_FILE = "data/routeCapacityDistribution"

# Optimization parameters
MAX_ROUTE_TIME = 90  # minutes
TARGET_CAPACITY_UTILIZATION = 0.85
MAX_BUSES = 15

# Output settings
RESULTS_FILE = f"annual_results_{CURRENT_YEAR}.json"
DISPLAY_LONG_ROUTES = True
