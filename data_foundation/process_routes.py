import json
import re

def parse_routes(filename):
    routes = []
    current_route = None
    
    with open(filename, 'r') as file:
        for line in file:
            line = line.strip()
            
            # Skip empty lines
            if not line:
                continue
                
            # Check for route header
            route_match = re.match(r'route\s+(\d+)', line, re.IGNORECASE)
            if route_match:
                if current_route:
                    routes.append(current_route)
                current_route = {
                    "route_id": int(route_match.group(1)),
                    "locations": []
                }
                continue
            
            # Check for markdown route header
            route_match = re.match(r'\*\*Route\s+(\d+)\*\*', line)
            if route_match:
                if current_route:
                    routes.append(current_route)
                current_route = {
                    "route_id": int(route_match.group(1)),
                    "locations": []
                }
                continue
            
            # Skip table headers
            if 'S.NO' in line or 'HALT' in line or 'Time' in line:
                continue
                
            # Parse location lines (numbered or bulleted)
            location_match = re.match(r'^\d+\s+(.+)', line)
            if location_match and current_route:
                location = location_match.group(1).strip()
                current_route["locations"].append(location)
                continue
                
            # Parse markdown bullet points
            bullet_match = re.match(r'^\*\s+(.+)', line)
            if bullet_match and current_route:
                location = bullet_match.group(1).strip()
                current_route["locations"].append(location)
    
    # Add the last route
    if current_route:
        routes.append(current_route)
    
    return routes

# Process the file
routes_data = parse_routes('route_directions.txt')

# Output as JSON
with open('vrp_routes.json', 'w') as f:
    json.dump(routes_data, f, indent=2)

print(f"Processed {len(routes_data)} routes")
print("Output saved to vrp_routes.json")
