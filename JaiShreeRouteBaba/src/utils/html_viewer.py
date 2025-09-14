import json
from typing import List
from ..models.models import Solution, Stop


class HTMLViewer:
    def create_interactive_map(self, solution: Solution, stops: List[Stop], output_path: str, depot_location: tuple = None):
        """Create an interactive HTML map using Leaflet"""
        
        # Use provided depot location or default
        if depot_location:
            depot_lat, depot_lon = depot_location
        else:
            depot_lat, depot_lon = 17.3850, 78.4867  # Fallback
        
        # Prepare route data
        routes_data = []
        for route in solution.routes:
            if not route.stops:
                continue
            
            route_coords = []
            for stop in route.stops:
                route_coords.append([stop.latitude, stop.longitude])
            
            routes_data.append({
                'bus_id': route.bus_id,
                'coordinates': route_coords,
                'distance': route.total_distance,
                'students': route.total_demand,
                'stops': [{'name': stop.name, 'demand': stop.demand} for stop in route.stops]
            })
        
        html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Bus Routes - Jai Shree Route Baba</title>
    <link rel="stylesheet" href="https://unpkg.com/leaflet@1.7.1/dist/leaflet.css" />
    <style>
        body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; }}
        #map {{ height: 600px; width: 100%; }}
        .info {{ margin: 20px 0; padding: 15px; background: #f5f5f5; border-radius: 5px; }}
        .route-info {{ margin: 10px 0; padding: 10px; background: white; border-left: 4px solid #007cba; }}
    </style>
</head>
<body>
    <h1>🚌 Bus Routes Visualization</h1>
    
    <div class="info">
        <strong>Summary:</strong> {solution.total_buses_used} buses serving {len(stops)} stops
        <br><strong>Total Distance:</strong> {solution.total_distance:.1f} km
    </div>
    
    <div id="map"></div>
    
    <div id="routes-list">
        <h2>Route Details</h2>
        {''.join([f'''
        <div class="route-info">
            <strong>Bus {route['bus_id']}</strong> - {len(route['stops'])} stops, {route['students']} students, {route['distance']:.1f} km
            <br><small>Stops: {', '.join([stop['name'] for stop in route['stops'][:5]])}{'...' if len(route['stops']) > 5 else ''}</small>
        </div>
        ''' for route in routes_data])}
    </div>

    <script src="https://unpkg.com/leaflet@1.7.1/dist/leaflet.js"></script>
    <script>
        const map = L.map('map').setView([{depot_lat}, {depot_lon}], 11);
        
        L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
            attribution: '© OpenStreetMap contributors'
        }}).addTo(map);
        
        // Add depot
        L.marker([{depot_lat}, {depot_lon}]).addTo(map)
            .bindPopup('<b>Central Depot</b><br>School Location');
        
        const colors = ['#e41a1c','#377eb8','#4daf4a','#984ea3','#ff7f00','#ffff33','#a65628','#f781bf','#999999','#66c2a5','#fc8d62','#8da0cb','#e78ac3','#a6d854','#ffd92f'];
        
        const routesData = {json.dumps(routes_data)};
        
        routesData.forEach((route, index) => {{
            const color = colors[index % colors.length];
            
            // Add route line
            const routeCoords = [[{depot_lat}, {depot_lon}], ...route.coordinates, [{depot_lat}, {depot_lon}]];
            L.polyline(routeCoords, {{color: color, weight: 3, opacity: 0.7}}).addTo(map)
                .bindPopup(`Bus ${{route.bus_id}}: ${{route.students}} students, ${{route.distance.toFixed(1)}} km`);
            
            // Add stop markers
            route.coordinates.forEach((coord, stopIndex) => {{
                L.circleMarker(coord, {{
                    radius: 6,
                    fillColor: color,
                    color: '#000',
                    weight: 1,
                    opacity: 1,
                    fillOpacity: 0.8
                }}).addTo(map)
                    .bindPopup(`<b>${{route.stops[stopIndex].name}}</b><br>Students: ${{route.stops[stopIndex].demand}}<br>Bus: ${{route.bus_id}}`);
            }});
        }});
    </script>
</body>
</html>"""
        
        with open(output_path, 'w') as f:
            f.write(html_content)
        
        print(f"Interactive map saved to: {output_path}")
