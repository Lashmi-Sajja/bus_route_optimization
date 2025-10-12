"""
Bus Fleet Configuration

Defines the fleet of vehicles available for the optimization.
"""

def get_fleet_data():
    """
    Returns the fleet configuration for the bus optimization problem.
    
    - total_buses: 15
    - capacity: 50 students per bus
    """
    
    fleet = {
        "buses": [{"id": f"Bus_{i+1}", "capacity": 50} for i in range(15)],
        "total_buses": 15,
        "default_capacity": 50
    }
    
    return fleet

if __name__ == "__main__":
    # Example of how to access the fleet data
    fleet_data = get_fleet_data()
    print(f"🚌 Fleet Configuration Loaded:")
    print(f"   Total Buses: {fleet_data['total_buses']}")
    print(f"   Default Capacity: {fleet_data['default_capacity']} students")
    print(f"   First bus details: {fleet_data['buses'][0]}")
