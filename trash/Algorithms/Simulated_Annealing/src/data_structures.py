from dataclasses import dataclass, field
from typing import List

@dataclass
class Route:
    """Represents a single bus route."""
    bus_id: int
    capacity: float
    stops: List[int] = field(default_factory=list)
    load: float = 0.0
    travel_time: float = 0.0

@dataclass
class Solution:
    """Represents a complete solution, containing a set of routes for all buses."""
    routes: List[Route] = field(default_factory=list)
    cost: float = float('inf')
