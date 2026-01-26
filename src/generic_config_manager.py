import yaml
import pandas as pd
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class GenericConfigManager:
    """
    Generic configuration manager for any educational institution.
    Handles minimal input requirements and auto-configuration.
    """
    
    def __init__(self, students_file: str, fleet_config_file: Optional[str] = None):
        self.students_file = students_file
        self.fleet_config_file = fleet_config_file
        self.students_data = self._load_students_data()
        self.fleet_config = self._load_fleet_config()
        
    def _load_students_data(self) -> List[Dict]:
        """Load student data from CSV file"""
        try:
            df = pd.read_csv(self.students_file)
            required_columns = ['student_id', 'student_name', 'pickup_location']
            
            for col in required_columns:
                if col not in df.columns:
                    raise ValueError(f"Required column '{col}' not found in students file")
            
            return df.to_dict('records')
        except Exception as e:
            logger.error(f"Error loading students data: {e}")
            raise
    
    def _load_fleet_config(self) -> Dict:
        """Load fleet configuration or use intelligent defaults"""
        if self.fleet_config_file:
            try:
                with open(self.fleet_config_file, 'r') as f:
                    config = yaml.safe_load(f)
                logger.info(f"Loaded custom fleet configuration from {self.fleet_config_file}")
                
                # Handle Happy Ride format (buses array)
                if 'buses' in config:
                    buses = config['buses']
                    return {
                        'total_buses': len(buses),
                        'bus_capacities': [bus['seat_capacity'] for bus in buses],
                        'bus_details': buses,
                        'max_route_time': 120,
                        'optimization_time_limit': 300
                    }
                # Handle generic format (fleet object)
                elif 'fleet' in config:
                    return config['fleet']
                else:
                    logger.warning("Unknown fleet config format. Using defaults.")
            except Exception as e:
                logger.warning(f"Error loading fleet config: {e}. Using defaults.")
        
        # Auto-calculate fleet requirements
        total_students = len(self.students_data)
        default_capacity = 50
        min_buses = max(1, (total_students + default_capacity - 1) // default_capacity)
        
        auto_config = {
            'total_buses': min_buses,
            'bus_capacity': default_capacity,
            'max_route_time': 120,
            'optimization_time_limit': 300
        }
        
        logger.info(f"Auto-configured fleet: {min_buses} buses for {total_students} students")
        return auto_config
    
    def get_system_parameters(self) -> Dict:
        """Get complete system parameters for optimization"""
        unique_locations = set(student['pickup_location'] for student in self.students_data)
        
        # Handle different fleet config formats
        if 'bus_capacities' in self.fleet_config:
            # Happy Ride format with individual bus capacities
            total_buses = self.fleet_config['total_buses']
            bus_capacities = self.fleet_config['bus_capacities']
        else:
            # Generic format with uniform capacity
            total_buses = self.fleet_config['total_buses']
            bus_capacity = self.fleet_config.get('bus_capacity', 50)
            bus_capacities = [bus_capacity] * total_buses
        
        return {
            'total_students': len(self.students_data),
            'total_buses': total_buses,
            'bus_capacities': bus_capacities,
            'unique_pickup_locations': len(unique_locations),
            'pickup_locations': sorted(list(unique_locations)),
            'max_route_time': self.fleet_config.get('max_route_time', 120),
            'optimization_time_limit': self.fleet_config.get('optimization_time_limit', 300),
            'depot_name': 'College Campus',
            'route_type': 'depot_to_terminus'
        }
    
    def validate_configuration(self) -> bool:
        """Validate that configuration is feasible"""
        total_students = len(self.students_data)
        
        # Calculate total capacity based on config format
        if 'bus_capacities' in self.fleet_config:
            total_capacity = sum(self.fleet_config['bus_capacities'])
        else:
            total_capacity = self.fleet_config['total_buses'] * self.fleet_config.get('bus_capacity', 50)
        
        if total_capacity < total_students:
            logger.error(f"Insufficient capacity: {total_capacity} < {total_students} students")
            return False
        
        if len(set(student['pickup_location'] for student in self.students_data)) < 2:
            logger.error("Need at least 2 different pickup locations")
            return False
        
        logger.info("✅ Configuration validation passed")
        return True
    
    def generate_fleet_config_template(self, output_file: str = 'fleet_config_template.yaml'):
        """Generate a template fleet configuration file"""
        total_students = len(self.students_data)
        recommended_buses = max(1, (total_students + 49) // 50)  # Round up for 50 capacity
        
        template = {
            'fleet': {
                'total_buses': recommended_buses,
                'bus_capacity': 50,
                'bus_details': [
                    {
                        'bus_id': f'Bus_{i+1:03d}',
                        'capacity': 50,
                        'terminus': f'Auto-assigned terminus {i+1}'
                    } for i in range(recommended_buses)
                ]
            },
            'optimization': {
                'max_route_time': 120,
                'time_limit_seconds': 300
            },
            'college_info': {
                'name': 'Your College Name',
                'depot_location': 'College Campus',
                'total_students': total_students
            }
        }
        
        with open(output_file, 'w') as f:
            yaml.dump(template, f, default_flow_style=False, indent=2)
        
        logger.info(f"Generated fleet configuration template: {output_file}")
        return output_file
