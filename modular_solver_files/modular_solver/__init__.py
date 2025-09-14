"""
Modular solver package for bus routing optimization.
"""

from .constraints import add_capacity_constraint, DataValidationError
from .solution_processor import process_and_print_solution

__version__ = "1.0.0"
__all__ = ["add_capacity_constraint", "process_and_print_solution", "DataValidationError"]
