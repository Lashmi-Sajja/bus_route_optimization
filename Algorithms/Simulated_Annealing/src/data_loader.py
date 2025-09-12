import json
import pandas as pd

class DataLoader:
    """Loads all necessary data from multiple sources and merges them."""

    def __init__(self, network_file_path: str, stops_file_path: str):
        """Initializes the DataLoader with paths to the network and stops files."""
        self.network_file_path = network_file_path
        self.stops_file_path = stops_file_path
        self.data = self._load_and_merge_data()

    def _load_and_merge_data(self) -> dict:
        """Loads the base network data and merges time window info from the stops CSV."""
        try:
            with open(self.network_file_path, 'r') as f:
                network_data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error loading {self.network_file_path}: {e}")
            return {}

        try:
            stops_df = pd.read_csv(self.stops_file_path)
        except FileNotFoundError as e:
            print(f"Error loading {self.stops_file_path}: {e}")
            return {}

        # Create a lookup for time windows from the stops dataframe
        time_windows = {}
        for _, row in stops_df.iterrows():
            earliest_val = row['earliest_arrival']
            latest_val = row['latest_arrival']
            
            # Correctly handle INF strings before converting to int
            earliest = 0 if pd.isna(earliest_val) or str(earliest_val).strip().upper() == 'INF' else int(float(earliest_val))
            latest = float('inf') if pd.isna(latest_val) or str(latest_val).strip().upper() == 'INF' else int(float(latest_val))
            
            time_windows[row['stop_name']] = {
                'earliest_arrival': earliest,
                'latest_arrival': latest
            }

        # Merge time windows into the node data
        for node in network_data.get("nodes", []):
            stop_name = node.get("name")
            if stop_name in time_windows:
                node['earliest_arrival'] = time_windows[stop_name]['earliest_arrival']
                node['latest_arrival'] = time_windows[stop_name]['latest_arrival']
            else:
                node['earliest_arrival'] = 0
                node['latest_arrival'] = float('inf')
        
        return network_data

    def get_network_data(self) -> dict:
        """Returns the merged and structured network data."""
        if not self.data:
            return {}

        # Extract destination_node_id and place it at the top level
        network_info = self.data.get("network_info", {})
        destination_node_id = network_info.get("destination_node_id")

        return {
            "nodes": self.data.get("nodes", []),
            "buses": self.data.get("buses", []),
            "time_matrix": self.data.get("time_matrix", []),
            "destination_node_id": destination_node_id
        }

# Example usage:
if __name__ == '__main__':
    # Path relative to the project root
    DATA_FILE_PATH = '../../data_foundation/unified_bus_network.json'
    
    loader = DataLoader(DATA_FILE_PATH)
    network_data = loader.get_network_data()

    if network_data:
        print("Data loaded successfully!")
        print(f"{len(network_data['nodes'])} nodes found.")
        print(f"{len(network_data['buses'])} buses found.")
        print(f"Time matrix dimensions: {len(network_data['time_matrix'])}x{len(network_data['time_matrix'][0]) if network_data['time_matrix'] else 0}")
