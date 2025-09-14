import json
import random

def create_travel_matrix():
    with open('data.json', 'r') as f:
        data = json.load(f)
    
    locations = data['locations']
    n = len(locations)
    
    # Create symmetric distance matrix
    matrix = [[0 for _ in range(n)] for _ in range(n)]
    
    for i in range(n):
        for j in range(i+1, n):
            # Placeholder distance (10-100 units)
            distance = random.randint(10, 100)
            matrix[i][j] = distance
            matrix[j][i] = distance  # Symmetric
    
    travel_data = {
        'locations': [loc['name'] for loc in locations],
        'distance_matrix': matrix,
        'depot_index': data['depot_index'],
        'num_locations': n
    }
    
    with open('travel_matrix.json', 'w') as f:
        json.dump(travel_data, f, indent=2)
    
    print(f"Travel matrix created for {n} locations")
    return matrix

if __name__ == "__main__":
    create_travel_matrix()
