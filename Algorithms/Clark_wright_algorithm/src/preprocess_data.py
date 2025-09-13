
import pandas as pd

def time_to_minutes(time_str):
    try:
        h, m = map(int, time_str.split(':'))
        return h * 60 + m
    except (ValueError, AttributeError):
        return None

def preprocess_data():
    """Loads and preprocesses data from the original Excel files."""
    # Load all student data
    students_df_first_year = pd.read_excel("data/raw_excel_data/First year.xlsx")
    students_df_second_year = pd.read_excel("data/raw_excel_data/Second year.xlsx")
    students_df_third_year = pd.read_excel("data/raw_excel_data/Third year.xlsx")
    students_df_fourth_year = pd.read_excel("data/raw_excel_data/Fourth year.xlsx")

    all_students_df = pd.concat([
        students_df_first_year,
        students_df_second_year,
        students_df_third_year,
        students_df_fourth_year
    ], ignore_index=True)

    # Load all route data
    route_6_df = pd.read_excel("data/raw_excel_data/Route_6.xlsx")
    route_13_df = pd.read_excel("data/raw_excel_data/Route_13.xlsx")
    route_8_df = pd.read_excel("data/raw_excel_data/Route_8.xlsx")
    route_10_df = pd.read_excel("data/raw_excel_data/Route_10.xlsx")

    all_stops_df = pd.concat([route_6_df, route_13_df, route_8_df, route_10_df], ignore_index=True).drop_duplicates(subset=["Stop Name"])
    all_stops_df = all_stops_df.reset_index(drop=True)
    all_stops_df['StopID'] = all_stops_df.index

    # Calculate demand
    all_students_df["Halt_Normalized"] = all_students_df["Halt"].str.lower().str.strip()
    all_stops_df["Stop Name_Normalized"] = all_stops_df["Stop Name"].str.lower().str.strip()
    demand_at_halts = all_students_df.groupby("Halt_Normalized").size().reset_index(name="Students")
    routes_with_demand_df = pd.merge(all_stops_df, demand_at_halts, left_on="Stop Name_Normalized", right_on="Halt_Normalized", how="left")
    routes_with_demand_df["Students"] = routes_with_demand_df["Students"].fillna(0).astype(int)

    # Create bus_stops.xlsx
    bus_stops_output = routes_with_demand_df[['StopID', 'Stop Name', 'Students']].rename(columns={'Stop Name': 'StopName'})
    # Add depot
    depot_df = pd.DataFrame([{'StopID': len(bus_stops_output), 'StopName': 'Depot', 'Students': 0}])
    bus_stops_output = pd.concat([bus_stops_output, depot_df], ignore_index=True)
    bus_stops_output.to_excel("data/bus_stops_combined.xlsx", index=False)

    # Calculate Travel Time Matrix
    route_dfs = [route_6_df, route_13_df, route_8_df, route_10_df]
    for df in route_dfs:
        df['Time_min'] = df['Time'].apply(time_to_minutes)

    adjacent_travel_times = {}
    depot_time_min = time_to_minutes("07:20")

    for r_df in route_dfs:
        stops = r_df["Stop Name"].tolist()
        times = r_df["Time_min"].tolist()
        if not stops or pd.isna(times[0]):
            continue
        # Ensure travel time from depot is positive
        time_from_depot = times[0] - depot_time_min
        adjacent_travel_times[("Depot", stops[0])] = time_from_depot if time_from_depot > 0 else 0
        for i in range(len(stops) - 1):
            if pd.notna(times[i]) and pd.notna(times[i+1]):
                time_diff = times[i+1] - times[i]
                adjacent_travel_times[(stops[i], stops[i+1])] = time_diff

    all_nodes = bus_stops_output['StopName'].tolist()
    stop_name_to_id = {name: i for i, name in enumerate(all_nodes)}
    time_matrix = pd.DataFrame(float('inf'), index=all_nodes, columns=all_nodes)
    
    for node in all_nodes:
        time_matrix.loc[node, node] = 0

    for (start, end), time in adjacent_travel_times.items():
        if start in stop_name_to_id and end in stop_name_to_id:
            time_matrix.loc[start, end] = time
            time_matrix.loc[end, start] = time

    # Floyd-Warshall
    for k in all_nodes:
        for i in all_nodes:
            for j in all_nodes:
                if time_matrix.loc[i, k] + time_matrix.loc[k, j] < time_matrix.loc[i, j]:
                    time_matrix.loc[i, j] = time_matrix.loc[i, k] + time_matrix.loc[k, j]

    time_matrix.to_excel("data/travel_times_combined.xlsx", index=True)

if __name__ == "__main__":
    preprocess_data()
    print("Data preprocessing complete. Created bus_stops_combined.xlsx and travel_times_combined.xlsx")
