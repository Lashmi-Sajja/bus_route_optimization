"""
Modular solver package for bus routing optimization.
"""

from .constraints import add_capacity_constraint, DataValidationError
from .solution_processor import process_and_print_solution
from .data_loader import load_routing_data
from .demand_transformer import transform_demands_to_passenger_units, get_transformation_summary

__version__ = "1.0.0"
__all__ = [
    "add_capacity_constraint", 
    "process_and_print_solution", 
    "load_routing_data",
    "transform_demands_to_passenger_units",
    "get_transformation_summary",
    "DataValidationError"
]
