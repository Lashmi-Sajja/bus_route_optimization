import pandas as pd
import googlemaps
import itertools

# Load your CSV
df = pd.read_csv("locations.csv")
locations = df["address"].tolist()

# Google Maps API
gmaps = googlemaps.Client(key="AIzaSyAXipLY93Mif5FG5-Ck6Z74ZxcZiUQ46NA")

edges = []
for a, b in itertools.combinations(locations, 2):
    result = gmaps.distance_matrix(a, b, mode="driving")
    time = result["rows"][0]["elements"][0]["duration"]["value"]  # seconds
    edges.append((a, b, time))

edges_df = pd.DataFrame(edges, columns=["From", "To", "TravelTime(s)"])
edges_df.to_csv("travel_times.csv", index=False)

