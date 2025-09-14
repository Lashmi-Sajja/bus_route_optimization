import json

# Read the route data
with open('/home/aps/bus_optimisation/route_data.json', 'r') as f:
    data = json.load(f)

print("STOPS WITHOUT COORDINATES:")
print("=" * 40)

missing_coords = []

for route_name, route_data in data['routes'].items():
    print(f"\n{route_name.upper()}:")
    route_missing = []
    
    for stop in route_data['stops']:
        coords = route_data['coordinates'][stop]
        if coords['latitude'] is None or coords['longitude'] is None:
            route_missing.append(stop)
            missing_coords.append(stop)
    
    if route_missing:
        for i, stop in enumerate(route_missing, 1):
            print(f"  {i}. {stop}")
    else:
        print("  All stops have coordinates")

print(f"\nTOTAL MISSING: {len(missing_coords)} stops")
print(f"TOTAL WITH COORDS: {data['summary']['stops_with_coordinates']} stops")
