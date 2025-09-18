"""
Solver Configuration Module
Person 1: VRP Solver Core Developer

Configuration parameters for the VRP solver
"""

class SolverConfig:
    """Configuration class for VRP solver parameters"""
    
    # Time limits
    DEFAULT_TIME_LIMIT = 30  # seconds
    MAX_ROUTE_TIME = 120     # minutes (2 hours)
    
    # Capacity settings
    DEFAULT_BUS_CAPACITY = 50
    CAPACITY_SLACK = 0       # No slack for capacity
    
    # Optimization settings
    VEHICLE_FIXED_COST = 1000  # Cost for using each vehicle
    CAPACITY_VIOLATION_PENALTY = 100000
    TIME_VIOLATION_PENALTY = 10000
    
    # Search parameters
    SOLUTION_LIMIT = 100
    
    @classmethod
    def get_default_config(cls):
        """Get default configuration dictionary"""
        return {
            'time_limit': cls.DEFAULT_TIME_LIMIT,
            'max_route_time': cls.MAX_ROUTE_TIME,
            'bus_capacity': cls.DEFAULT_BUS_CAPACITY,
            'capacity_slack': cls.CAPACITY_SLACK,
            'vehicle_fixed_cost': cls.VEHICLE_FIXED_COST,
            'capacity_penalty': cls.CAPACITY_VIOLATION_PENALTY,
            'time_penalty': cls.TIME_VIOLATION_PENALTY,
            'solution_limit': cls.SOLUTION_LIMIT
        }
    
    @classmethod
    def get_fast_config(cls):
        """Get configuration for fast solving (lower quality)"""
        config = cls.get_default_config()
        config.update({
            'time_limit': 10,
            'solution_limit': 50
        })
        return config
    
    @classmethod
    def get_quality_config(cls):
        """Get configuration for high quality solving (slower)"""
        config = cls.get_default_config()
        config.update({
            'time_limit': 120,
            'solution_limit': 500
        })
        return config
