import json

# Read route data and time matrix
with open('/home/aps/bus_optimisation/route_data.json', 'r') as f:
    route_data = json.load(f)

with open('/home/aps/bus_optimisation/time_matrix.json', 'r') as f:
    time_matrix = json.load(f)

def calculate_route_time(stops, matrix):
    total_time = 0
    segment_times = []
    
    for i in range(len(stops) - 1):
        current_stop = stops[i]
        next_stop = stops[i + 1]
        segment_time = matrix[current_stop][next_stop]
        segment_times.append((current_stop, next_stop, segment_time))
        total_time += segment_time
    
    return total_time, segment_times

print("🚌 ROUTE TRAVEL TIMES:")
print("=" * 60)

# Route 1
route_1_stops = route_data['routes']['route_1']['stops']
route_1_total, route_1_segments = calculate_route_time(route_1_stops, time_matrix['route_1']['time_matrix'])

print(f"\n🚌 ROUTE 1 - Total Time: {route_1_total:.2f} minutes ({route_1_total/60:.1f} hours)")
print("-" * 50)
for i, (from_stop, to_stop, time) in enumerate(route_1_segments, 1):
    print(f"{i:2d}. {from_stop[:25]:<25} → {to_stop[:25]:<25} {time:6.2f} min")

# Route 2
route_2_stops = route_data['routes']['route_2']['stops']
route_2_total, route_2_segments = calculate_route_time(route_2_stops, time_matrix['route_2']['time_matrix'])

print(f"\n🚌 ROUTE 2 - Total Time: {route_2_total:.2f} minutes ({route_2_total/60:.1f} hours)")
print("-" * 50)
for i, (from_stop, to_stop, time) in enumerate(route_2_segments, 1):
    print(f"{i:2d}. {from_stop[:25]:<25} → {to_stop[:25]:<25} {time:6.2f} min")

print(f"\n📊 SUMMARY:")
print(f"Route 1: {route_1_total:.2f} minutes ({route_1_total/60:.1f} hours) - {len(route_1_stops)} stops - 52 students")
print(f"Route 2: {route_2_total:.2f} minutes ({route_2_total/60:.1f} hours) - {len(route_2_stops)} stops - 49 students")
print(f"Average time per route: {(route_1_total + route_2_total)/2:.2f} minutes")
