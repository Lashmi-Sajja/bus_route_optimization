#!/usr/bin/env python3

from metrodraw.model.railmap import Railmap
from metrodraw.model.coord import Coord
from metrodraw.model.station import make_station
from metrodraw.render import render
import matplotlib.pyplot as plt

# Create a new rail map
m = Railmap()

# Create Central line stations
central = m.line(Coord(0, 0), "red", "Central")
central.station("Oxford Circus", loc="N")
central.station("Bond Street", loc="N", coord=Coord(1, 0))
central.station("Marble Arch", loc="N", coord=Coord(2, 0))
central.station("Lancaster Gate", loc="N", coord=Coord(3, 0))

# Create Northern line
northern = m.line(Coord(0, 2), "black", "Northern")
northern.station("King's Cross", loc="N")
northern.station("Angel", loc="N", coord=Coord(0, 3))
northern.station("Old Street", loc="N", coord=Coord(0, 4))

# Create Piccadilly line
piccadilly = m.line(Coord(0, -2), "blue", "Piccadilly")
piccadilly.station("Piccadilly Circus", loc="S")
piccadilly.station("Green Park", loc="S", coord=Coord(1, -2))
piccadilly.station("Hyde Park Corner", loc="S", coord=Coord(2, -2))

# Render the map
fig, ax = plt.subplots(figsize=(10, 8))
render(m, ax)
plt.title("Simple London Tube Map")
plt.tight_layout()
plt.savefig("tube_map.png", dpi=300, bbox_inches='tight')
plt.show()

print("Tube map saved as tube_map.png")
