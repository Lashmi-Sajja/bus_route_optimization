class Config:
    # Fleet configuration
    DEFAULT_BUS_CAPACITY = 50
    MAX_BUSES = 15  # Based on total demand of 718 students
    
    # Optimization parameters
    MAX_ROUTE_DISTANCE = 100.0  # km
    TIME_LIMIT_SECONDS = 30
    DISTANCE_PRECISION_FACTOR = 1000  # For OR-Tools integer scaling
    
    # Data paths
    FOUNDATION_DIR = "foundation"
    OUTPUT_DIR = "output"
