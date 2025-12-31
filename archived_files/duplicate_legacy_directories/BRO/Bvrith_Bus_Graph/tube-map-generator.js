const fs = require('fs');
const path = require('path');

// Read route data
function loadRouteData() {
    const routes = {};
    
    // Load routes from route345678 folder
    const route345678Path = './route345678';
    const files345678 = fs.readdirSync(route345678Path).filter(f => f.endsWith('.json'));
    
    files345678.forEach(file => {
        const data = JSON.parse(fs.readFileSync(path.join(route345678Path, file), 'utf8'));
        Object.assign(routes, data.routes);
    });
    
    return routes;
}

// Load coordinates
function loadCoordinates() {
    const coords = {};
    const csvData = fs.readFileSync('./locations_with_coords.csv', 'utf8');
    const lines = csvData.split('\n').slice(1); // Skip header
    
    lines.forEach(line => {
        if (line.trim()) {
            const [id, name, lat, lng] = line.split(',');
            coords[name.replace(/"/g, '')] = {
                lat: parseFloat(lat),
                lng: parseFloat(lng)
            };
        }
    });
    
    return coords;
}

// Generate SVG tube map
function generateTubeMap() {
    const routes = loadRouteData();
    const coordinates = loadCoordinates();
    
    // Calculate bounds
    let minLat = Infinity, maxLat = -Infinity;
    let minLng = Infinity, maxLng = -Infinity;
    
    Object.values(coordinates).forEach(coord => {
        minLat = Math.min(minLat, coord.lat);
        maxLat = Math.max(maxLat, coord.lat);
        minLng = Math.min(minLng, coord.lng);
        maxLng = Math.max(maxLng, coord.lng);
    });
    
    const width = 1200;
    const height = 800;
    const padding = 50;
    
    // Scale coordinates to SVG space
    function scaleCoord(lat, lng) {
        const x = padding + ((lng - minLng) / (maxLng - minLng)) * (width - 2 * padding);
        const y = height - padding - ((lat - minLat) / (maxLat - minLat)) * (height - 2 * padding);
        return { x, y };
    }
    
    let svg = `<svg width="${width}" height="${height}" xmlns="http://www.w3.org/2000/svg">
    <style>
        .route-line { fill: none; stroke-width: 4; }
        .station { fill: white; stroke: #333; stroke-width: 2; r: 6; }
        .station-label { font-family: Arial, sans-serif; font-size: 10px; fill: #333; }
        .route-3 { stroke: #e60012; }
        .route-4 { stroke: #0019a8; }
        .route-5 { stroke: #00a651; }
        .route-6 { stroke: #f57c00; }
        .route-7 { stroke: #9c27b0; }
        .route-8 { stroke: #795548; }
    </style>
    <rect width="${width}" height="${height}" fill="#f5f5f5"/>
`;
    
    const routeColors = {
        'route_3': 'route-3',
        'route_4': 'route-4',
        'route_5': 'route-5',
        'route_6': 'route-6',
        'route_7': 'route-7',
        'route_8': 'route-8'
    };
    
    const allStations = new Set();
    const stationPositions = {};
    
    // Draw route lines
    Object.entries(routes).forEach(([routeId, routeData]) => {
        const colorClass = routeColors[routeId] || 'route-3';
        let pathData = '';
        
        routeData.stops.forEach((stop, index) => {
            allStations.add(stop);
            
            if (coordinates[stop]) {
                const pos = scaleCoord(coordinates[stop].lat, coordinates[stop].lng);
                stationPositions[stop] = pos;
                
                if (index === 0) {
                    pathData += `M ${pos.x} ${pos.y}`;
                } else {
                    pathData += ` L ${pos.x} ${pos.y}`;
                }
            }
        });
        
        if (pathData) {
            svg += `    <path d="${pathData}" class="route-line ${colorClass}"/>\n`;
        }
    });
    
    // Draw stations
    Object.entries(stationPositions).forEach(([station, pos]) => {
        svg += `    <circle cx="${pos.x}" cy="${pos.y}" class="station"/>\n`;
        svg += `    <text x="${pos.x + 10}" y="${pos.y + 4}" class="station-label">${station}</text>\n`;
    });
    
    // Add legend
    svg += `    <g transform="translate(20, 20)">
        <rect width="200" height="150" fill="white" stroke="#333" stroke-width="1" opacity="0.9"/>
        <text x="10" y="20" font-family="Arial" font-size="14" font-weight="bold">Bus Routes</text>`;
    
    Object.entries(routeColors).forEach(([routeId, colorClass], index) => {
        const y = 40 + index * 20;
        svg += `        <line x1="10" y1="${y}" x2="30" y2="${y}" class="route-line ${colorClass}"/>
        <text x="35" y="${y + 4}" font-family="Arial" font-size="12">${routeId.replace('_', ' ').toUpperCase()}</text>`;
    });
    
    svg += `    </g>
</svg>`;
    
    return svg;
}

// Generate the map
const tubeMap = generateTubeMap();
fs.writeFileSync('./bvrit_tube_map.svg', tubeMap);
console.log('Tube map generated: bvrit_tube_map.svg');

// Also generate HTML version
const html = `<!DOCTYPE html>
<html>
<head>
    <title>BVRIT Bus Network Map</title>
    <style>
        body { margin: 0; padding: 20px; font-family: Arial, sans-serif; }
        .container { max-width: 1200px; margin: 0 auto; }
        h1 { text-align: center; color: #333; }
    </style>
</head>
<body>
    <div class="container">
        <h1>BVRIT Bus Network Map</h1>
        ${tubeMap}
    </div>
</body>
</html>`;

fs.writeFileSync('./bvrit_tube_map.html', html);
console.log('HTML version generated: bvrit_tube_map.html');
