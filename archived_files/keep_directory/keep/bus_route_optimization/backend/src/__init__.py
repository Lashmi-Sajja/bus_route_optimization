"""
Bus Route Optimization System

A comprehensive solution for optimizing bus routes using Vehicle Routing Problem (VRP) 
algorithms with Google OR-Tools.
"""

__version__ = "1.0.0"
__author__ = "Bus Route Optimization Team"

from .data_loader import DataLoader
from .solution_parser import SolutionParser
from .visualization import RouteVisualizer
from .optimization.vrp_solver import BusRouteOptimizer

__all__ = [
    'DataLoader',
    'SolutionParser', 
    'RouteVisualizer',
    'BusRouteOptimizer'
]