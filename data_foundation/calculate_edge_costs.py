
import pandas as pd
import googlemaps
import time
import os

# IMPORTANT: The API key previously used resulted in errors. 
# Before running this script, ensure the key below is valid and has the 
# "Directions API" enabled in your Google Cloud project.
# It is also recommended to manage your API key using environment variables.
API_KEY = "AIzaSyAXipLY93Mif5FG5-Ck6Z74ZxcZiUQ46NA" # Replace with your valid key

gmaps = googlemaps.Client(key=API_KEY)

def get_edge_costs(pairs_file, locations_file, output_file):
    """
    Calculates the travel time and distance for a filtered list of node pairs
    using the Google Maps Directions API.

    Args:
        pairs_file (str): CSV file with node pairs (node1_id, node2_id).
        locations_file (str): CSV file with location data including id and address.
        output_file (str): CSV file to save the edge costs.
    """
    try:
        pairs_df = pd.read_csv(pairs_file)
        locations_df = pd.read_csv(locations_file)
    except FileNotFoundError as e:
        print(f"Error: Could not find input file. {e}")
        return

    # Create a mapping from location ID to address for quick lookups
    id_to_address = pd.Series(locations_df.location.values, index=locations_df.id).to_dict()

    edge_costs = []

    print(f"Querying Google Maps Directions API for {len(pairs_df)} pairs...")

    for index, row in pairs_df.iterrows():
        node1_id = row['node1_id']
        node2_id = row['node2_id']

        origin_address = id_to_address.get(node1_id)
        destination_address = id_to_address.get(node2_id)

        if not origin_address or not destination_address:
            print(f"Warning: Could not find address for pair ({node1_id}, {node2_id}). Skipping.")
            continue

        try:
            # Get directions from the API
            directions_result = gmaps.directions(origin_address,
                                                 destination_address,
                                                 mode="driving")
            
            if directions_result:
                # Extract the primary leg of the route
                leg = directions_result[0]['legs'][0]
                
                travel_time_sec = leg['duration']['value']
                distance_m = leg['distance']['value']
                
                edge_costs.append({
                    'origin_id': node1_id,
                    'destination_id': node2_id,
                    'origin_address': origin_address,
                    'destination_address': destination_address,
                    'travel_time_seconds': travel_time_sec,
                    'distance_meters': distance_m
                })
                print(f"Successfully processed pair ({node1_id}, {node2_id}).")
            else:
                print(f"Warning: No directions found for pair ({node1_id}, {node2_id}).")

        except Exception as e:
            print(f"Error processing pair ({node1_id}, {node2_id}): {e}")
        
        # Add a small delay to respect API usage limits
        time.sleep(0.1)

    # Create a new DataFrame and save it
    output_df = pd.DataFrame(edge_costs)
    output_df.to_csv(output_file, index=False)

    print(f"\nEdge cost calculation complete. Results saved to {output_file}")

if __name__ == "__main__":
    base_path = "/home/aps/bus_optimisation/data_foundation/"
    pairs_csv = base_path + "filtered_pairs.csv"
    locations_csv = base_path + "locations_with_coords.csv"
    output_csv = base_path + "edge_costs.csv"
    get_edge_costs(pairs_csv, locations_csv, output_csv)
