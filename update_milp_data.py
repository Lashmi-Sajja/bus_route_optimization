import pandas as pd
import numpy as np

# 1. Correctly defined data from the user
bus_capacities = {1: 35, 2: 33, 3: 51}

# Combined student demand, accounting for stops in multiple routes
student_demand_data = {
    'BHASHYAM SCHOOL': 1, 'CALAVARY TEMPLE': 6, 'HAFEEZPET': 5, 'HYDERNAGAR': 1, 'KALIMANDIR': 2,
    'KONDAPUR': 5, 'KONDAPUR -RTO': 3, 'KOTHAGUDA X ROAD': 2,
    'MIYAPUR': 1, # Note: Miyapur is in Route 1 and 2, but only one student count is given.
    'MIYAPUR ALLWYN COLONY ‘X’ ROAD': 3, # Sum of 2 from R1 and 1 from R2
    'MIYAPUR X ROAD': 5, 'SUNCITY': 2, 'ASHOK NAGAR': 4, 'BEERAMGUDA': 2, 'DMART': 2, 'MUTHANGI': 2,
    'PATANCHERU': 2, 'SANGAREDDY X ROAD': 9, 'SANGAREDDY': 8, 'COCOCOLA': 2, 'AS RAO NAGAR': 5,
    'BAHADOORPALLY': 2, 'BOWENPALLY': 4, 'BOWENPALLY MARKET': 3, 'DAMMAIGUDA': 2, 'JEEDIMETLA BUS DEPO': 1,
    'KOMPALLY': 12, 'KUSHAY GUDA – CHARLLA PALLI ‘X’ ROAD': 2, 'NAGARAM': 4, 'NCL NORTH': 7, 'RADHIKA': 2,
    'SUCHITHRA': 7
}

route1_stops = ['HAFEEZPET', 'HYDERNAGAR', 'CALAVARY TEMPLE', 'MIYAPUR X ROAD', 'SUNCITY', 'KONDAPUR', 'KONDAPUR -RTO', 'MIYAPUR ALLWYN COLONY ‘X’ ROAD', 'KALIMANDIR', 'KOTHAGUDA X ROAD', 'MIYAPUR', 'BHASHYAM SCHOOL']
route2_stops = ['MIYAPUR', 'SANGAREDDY X ROAD', 'SANGAREDDY', 'MUTHANGI', 'ASHOK NAGAR', 'PATANCHERU', 'COCOCOLA', 'BEERAMGUDA', 'MIYAPUR ALLWYN COLONY ‘X’ ROAD', 'DMART']
route3_stops = ['KUSHAY GUDA – CHARLLA PALLI ‘X’ ROAD', 'AS RAO NAGAR', 'NAGARAM', 'SUCHITHRA', 'NCL NORTH', 'DAMMAIGUDA', 'KOMPALLY', 'BAHADOORPALLY', 'JEEDIMETLA BUS DEPO', 'BOWENPALLY MARKET', 'BOWENPALLY', 'RADHIKA']

# 2. Create and save buses.csv
buses_df = pd.DataFrame(list(bus_capacities.items()), columns=['bus_id', 'capacity'])
buses_df.to_csv("Algorithms/MILP/data/input/buses.csv", index=False)
print("---"Updated buses.csv"---")
print(buses_df.to_string())

# 3. Create and save stops.csv
all_stops_raw = route1_stops + route2_stops + route3_stops
all_stops_ordered = sorted(list(set([s.strip().upper() for s in all_stops_raw])))
depot_name = "COLLEGE CAMPUS"
if depot_name not in all_stops_ordered:
    all_stops_ordered.append(depot_name)

stops_data = []
for i, stop_name in enumerate(all_stops_ordered):
    demand = student_demand_data.get(stop_name.upper(), 0)
    stops_data.append({
        "node_id": i,
        "stop_name": stop_name,
        "student_demand": demand,
        "earliest_arrival": 0,
        "latest_arrival": 9999
    })

stops_final_df = pd.DataFrame(stops_data)
stops_final_df.to_csv("Algorithms/MILP/data/input/stops.csv", index=False)
print("\n--- Updated stops.csv ---")
print(stops_final_df.to_string())

# 4. Create and save time_matrix.csv
stop_names = stops_final_df["stop_name"].tolist()
num_stops = len(stop_names)
time_matrix = pd.DataFrame(15, index=stop_names, columns=stop_names)
np.fill_diagonal(time_matrix.values, 0)

def set_sequential_times(route_list, matrix):
    cleaned_route = [s.strip().upper() for s in route_list]
    for i in range(len(cleaned_route) - 1):
        stop1 = cleaned_route[i]
        stop2 = cleaned_route[i+1]
        if stop1 in matrix.index and stop2 in matrix.index:
            matrix.loc[stop1, stop2] = 5
            matrix.loc[stop2, stop1] = 5

set_sequential_times(route1_stops, time_matrix)
set_sequential_times(route2_stops, time_matrix)
set_sequential_times(route3_stops, time_matrix)

for stop in stop_names:
    if stop != depot_name:
        time_matrix.loc[stop, depot_name] = 20
        time_matrix.loc[depot_name, stop] = 20

time_matrix.to_csv("Algorithms/MILP/data/input/time_matrix.csv")
print("\n--- Updated time_matrix.csv (with rough estimates) ---")
print("Default time: 15 mins. Sequential stops: 5 mins. Depot travel: 20 mins.")
