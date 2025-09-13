
import pandas as pd
from sklearn.neighbors import NearestNeighbors
import numpy as np

def filter_bus_route_pairs(input_file="locations_with_coords.csv", output_file="filtered_pairs.csv"):
    """
    Reduces the number of node pairs for bus route optimization using a 
    spatially-aware k-Nearest Neighbors (k-NN) approach.

    Args:
        input_file (str): Path to the CSV file containing locations with coordinates.
        output_file (str): Path to save the filtered list of node pairs.
    """
    # --- Configuration ---
    K_NEIGHBORS = 5  # Number of neighbors for each regular stop
    M_NEIGHBORS_CRITICAL = 20  # Number of neighbors for critical nodes (school/depots)
    CRITICAL_NODE_IDS = {
        "school": [29],  # College Campus
        "depots": [57, 76, 141]  # JEEDIMETLA BUS DEPO, KUSHAY GUDA BUS DEPOT, UPPAL depot
    }

    # --- Load Data ---
    try:
        # Read CSV with proper handling of commas in names
        df = pd.read_csv(input_file, sep=',', quotechar='"', quoting=1)
        # Ensure latitude and longitude are numeric
        df['latitude'] = pd.to_numeric(df['latitude'], errors='coerce')
        df['longitude'] = pd.to_numeric(df['longitude'], errors='coerce')
        # Drop rows with invalid coordinates
        df.dropna(subset=['latitude', 'longitude'], inplace=True)
        print(f"Loaded {len(df)} locations successfully")
    except FileNotFoundError:
        print(f"Error: Input file not found at {input_file}")
        return
    except Exception as e:
        print(f"Error reading CSV: {e}")
        return

    all_critical_ids = CRITICAL_NODE_IDS["school"] + CRITICAL_NODE_IDS["depots"]
    
    # --- Separate Critical and Regular Nodes ---
    critical_nodes_df = df[df['id'].isin(all_critical_ids)]
    regular_nodes_df = df[~df['id'].isin(all_critical_ids)]

    if regular_nodes_df.empty:
        print("No regular nodes found. Exiting.")
        return

    # --- k-NN for Regular Nodes ---
    print(f"Finding {K_NEIGHBORS} nearest neighbors for {len(regular_nodes_df)} regular nodes...")
    coords = regular_nodes_df[['latitude', 'longitude']].values
    knn = NearestNeighbors(n_neighbors=K_NEIGHBORS + 1, algorithm='ball_tree')
    knn.fit(coords)
    distances, indices = knn.kneighbors(coords)

    regular_pairs = set()
    for i, node_id in enumerate(regular_nodes_df['id']):
        # Start from 1 to exclude the node itself
        for j in range(1, indices.shape[1]):
            neighbor_index = indices[i, j]
            neighbor_id = regular_nodes_df.iloc[neighbor_index]['id']
            # Add pair in a consistent order to handle duplicates
            pair = tuple(sorted((node_id, neighbor_id)))
            regular_pairs.add(pair)
    print(f"Generated {len(regular_pairs)} pairs from regular nodes.")

    # --- Connections for Critical Nodes ---
    print(f"Finding {M_NEIGHBORS_CRITICAL} nearest neighbors for critical nodes...")
    critical_pairs = set()
    if not critical_nodes_df.empty:
        regular_coords = regular_nodes_df[['latitude', 'longitude']].values
        
        # Fit KNN on regular nodes to find neighbors for critical nodes
        knn_critical = NearestNeighbors(n_neighbors=M_NEIGHBORS_CRITICAL, algorithm='ball_tree')
        knn_critical.fit(regular_coords)

        for _, critical_node in critical_nodes_df.iterrows():
            critical_coord = critical_node[['latitude', 'longitude']].values.reshape(1, -1)
            distances, indices = knn_critical.kneighbors(critical_coord)
            
            for neighbor_index in indices[0]:
                neighbor_id = regular_nodes_df.iloc[neighbor_index]['id']
                pair = tuple(sorted((critical_node['id'], neighbor_id)))
                critical_pairs.add(pair)
    print(f"Generated {len(critical_pairs)} pairs from critical nodes.")

    # --- Combine and Save ---
    final_pairs = sorted(list(regular_pairs.union(critical_pairs)))
    
    # Create a DataFrame from the pairs
    pairs_df = pd.DataFrame(final_pairs, columns=['node1_id', 'node2_id'])
    
    # Map IDs back to names for readability
    id_to_name = pd.Series(df.name.values, index=df.id).to_dict()
    pairs_df['node1_name'] = pairs_df['node1_id'].map(id_to_name)
    pairs_df['node2_name'] = pairs_df['node2_id'].map(id_to_name)
    
    pairs_df.to_csv(output_file, index=False)

    print(f"\nTotal unique pairs: {len(final_pairs)}")
    print(f"Filtered pairs saved to {output_file}")

if __name__ == "__main__":
    # Use absolute paths for robustness
    base_path = "/home/aps/bus_optimisation/data_foundation/"
    input_csv = base_path + "locations_with_coords.csv"
    output_csv = base_path + "filtered_pairs.csv"
    filter_bus_route_pairs(input_csv, output_csv)
