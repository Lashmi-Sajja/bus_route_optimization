"""
VRP Solver Package
Person 1: VRP Solver Core Developer

Main package for Vehicle Routing Problem solver implementation
"""

from .vrp_solver import VRPSolver
from .constraints import ConstraintManager
from .objective_functions import ObjectiveManager
from .solver_config import SolverConfig

__all__ = ['VRPSolver', 'ConstraintManager', 'ObjectiveManager', 'SolverConfig']
