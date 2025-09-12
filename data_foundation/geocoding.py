import pandas as pd
from geopy.geocoders import Nominatim
import time

INPUT_FILE = "locations.csv"
OUTPUT_FILE = "locations_with_coords.csv"

geolocator = Nominatim(user_agent="bus_routing_project")

df = pd.read_csv(INPUT_FILE)

if "location" not in df.columns:
    raise ValueError("CSV must have a column named 'location'")

latitudes = []
longitudes = []

for i, loc in enumerate(df["location"]):
    try:
        location = geolocator.geocode(loc)
        if location:
            lat, lon = location.latitude, location.longitude
        else:
            lat, lon = None, None

        latitudes.append(lat)
        longitudes.append(lon)

        print(f"[{i+1}/{len(df)}] {loc} -> ({lat}, {lon})")

        time.sleep(1)  # important: respect Nominatim's rate limit

    except Exception as e:
        print(f"Error geocoding {loc}: {e}")
        latitudes.append(None)
        longitudes.append(None)

df["latitude"] = latitudes
df["longitude"] = longitudes

df.to_csv(OUTPUT_FILE, index=False)
print(f"✅ Geocoded locations saved to {OUTPUT_FILE}")

