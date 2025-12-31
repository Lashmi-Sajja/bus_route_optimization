const fs = require('fs');
const path = require('path');

// Read all route data from both folders
function loadAllRouteData() {
    const routes = {};
    
    // Load routes from route345678 folder
    const route345678Path = './route345678';
    if (fs.existsSync(route345678Path)) {
        const files345678 = fs.readdirSync(route345678Path).filter(f => f.endsWith('.json'));
        
        files345678.forEach(file => {
            try {
                const data = JSON.parse(fs.readFileSync(path.join(route345678Path, file), 'utf8'));
                Object.assign(routes, data.routes);
            } catch (e) {
                console.log(`Skipping ${file}: ${e.message}`);
            }
        });
    }
    
    // Load routes from route910131415 folder (if any JSON files exist)
    const route910131415Path = './route910131415';
    if (fs.existsSync(route910131415Path)) {
        const files910131415 = fs.readdirSync(route910131415Path).filter(f => f.endsWith('.json'));
        
        files910131415.forEach(file => {
            try {
                const data = JSON.parse(fs.readFileSync(path.join(route910131415Path, file), 'utf8'));
                Object.assign(routes, data.routes);
            } catch (e) {
                console.log(`Skipping ${file}: ${e.message}`);
            }
        });
    }
    
    return routes;
}

// Load coordinates with fallback positioning
function loadCoordinates() {
    const coords = {};
    
    try {
        const csvData = fs.readFileSync('./locations_with_coords.csv', 'utf8');
        const lines = csvData.split('\n').slice(1); // Skip header
        
        lines.forEach(line => {
            if (line.trim()) {
                const parts = line.split(',');
                if (parts.length >= 4) {
                    const name = parts[1].replace(/"/g, '').trim();
                    const lat = parseFloat(parts[2]);
                    const lng = parseFloat(parts[3]);
                    
                    if (!isNaN(lat) && !isNaN(lng)) {
                        coords[name] = { lat, lng };
                    }
                }
            }
        });
    } catch (e) {
        console.log('Could not load coordinates file:', e.message);
    }
    
    return coords;
}

// Generate fallback coordinates for missing stations
function generateFallbackCoordinates(routes, existingCoords) {
    const allStops = new Set();
    Object.values(routes).forEach(route => {
        route.stops.forEach(stop => allStops.add(stop));
    });
    
    const coords = { ...existingCoords };
    const baseLat = 17.4500;
    const baseLng = 78.4500;
    let offsetIndex = 0;
    
    allStops.forEach(stop => {
        if (!coords[stop]) {
            // Generate coordinates in a grid pattern
            const row = Math.floor(offsetIndex / 10);
            const col = offsetIndex % 10;
            coords[stop] = {
                lat: baseLat + (row * 0.01),
                lng: baseLng + (col * 0.01)
            };
            offsetIndex++;
        }
    });
    
    return coords;
}

// Generate interactive HTML tube map
function generateInteractiveTubeMap() {
    const routes = loadAllRouteData();
    const coordinates = loadCoordinates();
    const allCoords = generateFallbackCoordinates(routes, coordinates);
    
    console.log(`Loaded ${Object.keys(routes).length} routes`);
    console.log(`Routes: ${Object.keys(routes).join(', ')}`);
    
    const routeColors = {
        'route_3': '#e74c3c',
        'route_4': '#3498db', 
        'route_5': '#2ecc71',
        'route_6': '#f39c12',
        'route_7': '#9b59b6',
        'route_8': '#34495e',
        'route_9': '#e67e22',
        'route_10': '#1abc9c',
        'route_13': '#f1c40f',
        'route_14': '#8e44ad',
        'route_15': '#95a5a6'
    };
    
    const html = `<!DOCTYPE html>
<html>
<head>
    <title>BVRIT Complete Bus Network Map</title>
    <script src="https://d3js.org/d3.v7.min.js"></script>
    <style>
        body { 
            margin: 0; 
            padding: 20px; 
            font-family: 'Segoe UI', Arial, sans-serif; 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container { 
            max-width: 1400px; 
            margin: 0 auto; 
            background: white;
            border-radius: 12px;
            padding: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        h1 { 
            text-align: center; 
            color: #2c3e50; 
            margin-bottom: 30px;
            font-size: 2.5em;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
        }
        #map { 
            background: #f8f9fa; 
            border-radius: 8px; 
            box-shadow: inset 0 2px 4px rgba(0,0,0,0.1);
            border: 2px solid #e9ecef;
        }
        .route-line { 
            fill: none; 
            stroke-width: 5; 
            stroke-linecap: round;
            opacity: 0.8;
            transition: all 0.3s ease;
        }
        .route-line:hover {
            stroke-width: 8;
            opacity: 1;
        }
        .station { 
            fill: white; 
            stroke-width: 3;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        .station:hover {
            r: 12;
            stroke-width: 4;
        }
        .station-label { 
            font-size: 10px; 
            font-weight: 500;
            pointer-events: none;
            text-shadow: 1px 1px 2px rgba(255,255,255,0.8);
        }
        .legend { 
            background: rgba(255,255,255,0.95); 
            border-radius: 8px; 
            padding: 20px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        }
        .route-info {
            position: absolute;
            background: rgba(0,0,0,0.8);
            color: white;
            padding: 10px;
            border-radius: 6px;
            font-size: 12px;
            pointer-events: none;
            opacity: 0;
            transition: opacity 0.3s ease;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚌 BVRIT Complete Bus Network Map</h1>
        <svg id="map" width="1200" height="800"></svg>
        <div class="route-info" id="tooltip"></div>
    </div>

    <script>
        const routes = ${JSON.stringify(routes, null, 2)};
        const coordinates = ${JSON.stringify(allCoords, null, 2)};
        const routeColors = ${JSON.stringify(routeColors, null, 2)};

        const svg = d3.select("#map");
        const tooltip = d3.select("#tooltip");
        const width = 1200;
        const height = 800;
        const padding = 80;

        // Calculate bounds
        const lats = Object.values(coordinates).map(d => d.lat);
        const lngs = Object.values(coordinates).map(d => d.lng);
        const minLat = d3.min(lats), maxLat = d3.max(lats);
        const minLng = d3.min(lngs), maxLng = d3.max(lngs);

        // Scale functions
        const xScale = d3.scaleLinear()
            .domain([minLng, maxLng])
            .range([padding, width - padding]);
        
        const yScale = d3.scaleLinear()
            .domain([minLat, maxLat])
            .range([height - padding, padding]);

        // Draw routes
        Object.entries(routes).forEach(([routeId, routeData]) => {
            const color = routeColors[routeId] || '#95a5a6';
            
            const line = d3.line()
                .x(d => xScale(coordinates[d].lng))
                .y(d => yScale(coordinates[d].lat))
                .curve(d3.curveCardinal.tension(0.2));

            const validStops = routeData.stops.filter(stop => coordinates[stop]);
            
            if (validStops.length > 1) {
                svg.append("path")
                    .datum(validStops)
                    .attr("class", \`route-line \${routeId}\`)
                    .attr("d", line)
                    .style("stroke", color)
                    .on("mouseover", function(event) {
                        tooltip.style("opacity", 1)
                            .html(\`<strong>\${routeId.toUpperCase()}</strong><br/>Stops: \${validStops.length}\`)
                            .style("left", (event.pageX + 10) + "px")
                            .style("top", (event.pageY - 10) + "px");
                    })
                    .on("mouseout", function() {
                        tooltip.style("opacity", 0);
                    });
            }
        });

        // Collect all unique stations
        const allStations = new Set();
        Object.values(routes).forEach(route => {
            route.stops.forEach(stop => {
                if (coordinates[stop]) allStations.add(stop);
            });
        });

        // Draw stations
        svg.selectAll(".station")
            .data(Array.from(allStations))
            .enter()
            .append("circle")
            .attr("class", "station")
            .attr("cx", d => xScale(coordinates[d].lng))
            .attr("cy", d => yScale(coordinates[d].lat))
            .attr("r", 6)
            .style("stroke", "#2c3e50")
            .on("mouseover", function(event, d) {
                d3.select(this).attr("r", 10);
                tooltip.style("opacity", 1)
                    .html(\`<strong>\${d}</strong>\`)
                    .style("left", (event.pageX + 10) + "px")
                    .style("top", (event.pageY - 10) + "px");
            })
            .on("mouseout", function() {
                d3.select(this).attr("r", 6);
                tooltip.style("opacity", 0);
            });

        // Add station labels (only for major stations to avoid clutter)
        const majorStations = ["COLLEGE CAMPUS", "JNTU", "HITECHCITY", "MADHAPUR", "AMEERPET"];
        svg.selectAll(".station-label")
            .data(Array.from(allStations).filter(station => 
                majorStations.includes(station) || 
                station.includes("COLLEGE") ||
                station.length < 15
            ))
            .enter()
            .append("text")
            .attr("class", "station-label")
            .attr("x", d => xScale(coordinates[d].lng) + 8)
            .attr("y", d => yScale(coordinates[d].lat) + 3)
            .text(d => d.length > 20 ? d.substring(0, 17) + "..." : d)
            .style("fill", "#2c3e50");

        // Add legend
        const legend = svg.append("g")
            .attr("class", "legend")
            .attr("transform", "translate(20, 20)");

        const legendHeight = Object.keys(routes).length * 25 + 40;
        legend.append("rect")
            .attr("width", 200)
            .attr("height", legendHeight)
            .style("fill", "rgba(255,255,255,0.95)")
            .style("stroke", "#bdc3c7")
            .style("rx", 8);

        legend.append("text")
            .attr("x", 15)
            .attr("y", 25)
            .text("Bus Routes")
            .style("font-size", "16px")
            .style("font-weight", "bold")
            .style("fill", "#2c3e50");

        Object.entries(routes).forEach(([routeId, routeData], i) => {
            const y = 45 + i * 25;
            const color = routeColors[routeId] || '#95a5a6';
            
            legend.append("line")
                .attr("x1", 15)
                .attr("y1", y)
                .attr("x2", 45)
                .attr("y2", y)
                .style("stroke", color)
                .style("stroke-width", 5);
            
            legend.append("text")
                .attr("x", 55)
                .attr("y", y + 4)
                .text(\`\${routeId.replace('_', ' ').toUpperCase()} (\${routeData.stops.length} stops)\`)
                .style("font-size", "12px")
                .style("fill", "#2c3e50");
        });

        // Add title
        svg.append("text")
            .attr("x", width / 2)
            .attr("y", 30)
            .attr("text-anchor", "middle")
            .text("Interactive Bus Route Network")
            .style("font-size", "18px")
            .style("font-weight", "bold")
            .style("fill", "#34495e");
    </script>
</body>
</html>`;
    
    return html;
}

// Generate the comprehensive map
const comprehensiveMap = generateInteractiveTubeMap();
fs.writeFileSync('./bvrit_comprehensive_tube_map.html', comprehensiveMap);
console.log('Comprehensive interactive tube map generated: bvrit_comprehensive_tube_map.html');
