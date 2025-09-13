const fs = require('fs');
const csv = require('csv-parser');

// Haversine distance calculation
function haversineDistance(lat1, lon1, lat2, lon2) {
    const R = 6371; // Earth's radius in kilometers
    const dLat = (lat2 - lat1) * Math.PI / 180;
    const dLon = (lon2 - lon1) * Math.PI / 180;
    const a = Math.sin(dLat/2) * Math.sin(dLat/2) +
              Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
              Math.sin(dLon/2) * Math.sin(dLon/2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
    return R * c;
}

// Calculate travel time based on Hyderabad RTC parameters
function calculateTravelTime(distanceKm) {
    const busSpeedKmh = 18; // Hyderabad RTC bus speed
    const baseTimeMinutes = (distanceKm / busSpeedKmh) * 60;
    const stopTimeMinutes = distanceKm * 1; // +1 minute per km for stops
    const totalTime = baseTimeMinutes + stopTimeMinutes;
    return Math.max(totalTime, 5); // Minimum 5 minutes
}

async function calculateEdgeCosts() {
    // Load locations
    const locations = {};
    await new Promise((resolve, reject) => {
        fs.createReadStream('locations_with_coords.csv')
            .pipe(csv())
            .on('data', (row) => {
                locations[row.id] = {
                    name: row.name,
                    lat: parseFloat(row.latitude),
                    lon: parseFloat(row.longitude)
                };
            })
            .on('end', resolve)
            .on('error', reject);
    });

    console.log(`Loaded ${Object.keys(locations).length} locations`);

    // Process filtered pairs and calculate costs
    const edgeCosts = [];
    await new Promise((resolve, reject) => {
        fs.createReadStream('filtered_pairs.csv')
            .pipe(csv())
            .on('data', (row) => {
                const node1 = locations[row.node1_id];
                const node2 = locations[row.node2_id];
                
                if (node1 && node2) {
                    const distance = haversineDistance(node1.lat, node1.lon, node2.lat, node2.lon);
                    const travelTime = calculateTravelTime(distance);
                    
                    edgeCosts.push({
                        node1_id: row.node1_id,
                        node2_id: row.node2_id,
                        node1_name: row.node1_name,
                        node2_name: row.node2_name,
                        distance_km: distance.toFixed(3),
                        travel_time_minutes: travelTime.toFixed(2)
                    });
                }
            })
            .on('end', resolve)
            .on('error', reject);
    });

    console.log(`Calculated costs for ${edgeCosts.length} pairs`);

    // Save to CSV
    const csvHeader = 'node1_id,node2_id,node1_name,node2_name,distance_km,travel_time_minutes\n';
    const csvContent = edgeCosts.map(edge => 
        `${edge.node1_id},${edge.node2_id},"${edge.node1_name}","${edge.node2_name}",${edge.distance_km},${edge.travel_time_minutes}`
    ).join('\n');
    
    fs.writeFileSync('filtered_edge_costs.csv', csvHeader + csvContent);
    console.log('Edge costs saved to filtered_edge_costs.csv');

    // Generate summary statistics
    const distances = edgeCosts.map(e => parseFloat(e.distance_km));
    const times = edgeCosts.map(e => parseFloat(e.travel_time_minutes));
    
    console.log('\nSummary Statistics:');
    console.log(`Distance - Min: ${Math.min(...distances).toFixed(2)}km, Max: ${Math.max(...distances).toFixed(2)}km, Avg: ${(distances.reduce((a,b) => a+b, 0)/distances.length).toFixed(2)}km`);
    console.log(`Travel Time - Min: ${Math.min(...times).toFixed(2)}min, Max: ${Math.max(...times).toFixed(2)}min, Avg: ${(times.reduce((a,b) => a+b, 0)/times.length).toFixed(2)}min`);
}

calculateEdgeCosts().catch(console.error);
