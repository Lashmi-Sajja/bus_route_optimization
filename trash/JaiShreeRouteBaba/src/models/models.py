from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Stop:
    id: int
    name: str
    latitude: float
    longitude: float
    demand: int = 1  # Number of students


@dataclass
class Bus:
    id: int
    capacity: int
    start_location: Optional[Stop] = None


@dataclass
class Route:
    bus_id: int
    stops: List[Stop]
    total_distance: float = 0.0
    total_demand: int = 0


@dataclass
class Solution:
    routes: List[Route]
    total_distance: float = 0.0
    total_buses_used: int = 0
