#!/usr/bin/env python3

from metrodraw.model.railmap import Railmap
from metrodraw.model.coord import Coord
from metrodraw.render import render
import matplotlib.pyplot as plt

# Create rail map
m = Railmap()

# Route 1 - Red Line (East from BVRITH)
route1 = m.line(Coord(0, 0), "red", "Route 1")
route1.station("BVRITH", loc="W")
route1.segment("E")
route1.station("Kothaguda", loc="N")
route1.segment("E")
route1.station("Kondapur", loc="N")
route1.segment("E")
route1.station("Gachibowli", loc="N")

# Route 2 - Blue Line (North)
route2 = m.line(Coord(0, 1), "blue", "Route 2")
route2.station("JNTU", loc="S")
route2.segment("N")
route2.station("Kukatpally", loc="E")
route2.segment("N")
route2.station("KPHB", loc="E")

# Route 3 - Green Line (West)
route3 = m.line(Coord(-1, 0), "green", "Route 3")
route3.station("Nizampet", loc="E")
route3.segment("W")
route3.station("Ameerpet", loc="S")
route3.segment("W")
route3.station("Somajiguda", loc="S")

# Route 4 - Orange Line (South)
route4 = m.line(Coord(0, -1), "orange", "Route 4")
route4.station("Miyapur", loc="N")
route4.segment("S")
route4.station("Hi-Tech City", loc="W")
route4.segment("S")
route4.station("Jubilee Hills", loc="W")

# Render the map
fig, ax = plt.subplots(figsize=(12, 10))
render(m, ax)
plt.title("BVRIT Bus Network - Tube Map", fontsize=16, fontweight='bold')
plt.tight_layout()
plt.savefig("bvrit_tube_map.png", dpi=300, bbox_inches='tight')
plt.show()

print("BVRIT tube map created successfully!")
