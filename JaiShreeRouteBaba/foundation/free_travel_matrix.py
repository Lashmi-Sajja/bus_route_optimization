import json
import requests
import time

def get_coordinates_nominatim(location_name):
    """Get coordinates using free Nominatim geocoding"""
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        'q': f"{location_name}, Hyderabad, India",
        'format': 'json',
        'limit': 1
    }
    headers = {'User-Agent': 'RouteOptimizer/1.0'}
    
    response = requests.get(url, params=params, headers=headers)
    time.sleep(1)  # Rate limiting
    
    if response.json():
        result = response.json()[0]
        return float(result['lat']), float(result['lon'])
    return None, None

def haversine_distance(lat1, lon1, lat2, lon2):
    """Calculate distance using haversine formula"""
    import math
    
    R = 6371000  # Earth radius in meters
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c

def create_free_travel_matrix():
    with open('data.json', 'r') as f:
        data = json.load(f)
    
    locations = [loc['name'] for loc in data['locations']]
    n = len(locations)
    
    # Get coordinates for all locations
    coordinates = []
    print("Getting coordinates...")
    for i, location in enumerate(locations):
        lat, lon = get_coordinates_nominatim(location)
        coordinates.append((lat, lon))
        print(f"{i+1}/{n}: {location} -> {lat}, {lon}")
    
    # Calculate distance matrix
    distance_matrix = [[0 for _ in range(n)] for _ in range(n)]
    
    for i in range(n):
        for j in range(n):
            if i != j and coordinates[i][0] and coordinates[j][0]:
                distance = haversine_distance(
                    coordinates[i][0], coordinates[i][1],
                    coordinates[j][0], coordinates[j][1]
                )
                distance_matrix[i][j] = int(distance)
    
    # Save results
    free_matrix = {
        'locations': locations,
        'coordinates': coordinates,
        'distance_matrix_meters': distance_matrix,
        'depot_index': data['depot_index'],
        'num_locations': n,
        'method': 'OpenStreetMap + Haversine'
    }
    
    with open('free_travel_matrix.json', 'w') as f:
        json.dump(free_matrix, f, indent=2)
    
    print(f"Free travel matrix created for {n} locations")

if __name__ == "__main__":
    create_free_travel_matrix()
