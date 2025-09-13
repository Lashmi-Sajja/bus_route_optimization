
import React, { useState, useMemo } from 'react';
import { Clock, MapPin, Bus } from 'lucide-react';

const BusTravelCalculator = () => {
  // Location data
  const locations = {
    1: { name: "3 Monkeys circle (pragathi nagar)", lat: 17.511812, lng: 78.387642 },
    4: { name: "APHB Colony Arch,IDPL Cross Roads", lat: 17.484707, lng: 78.448927 },
    7: { name: "Allwyn colony Phase 1(JAGATHGIRI GUTTA)", lat: 17.502926, lng: 78.420918 },
    10: { name: "BAHADOORPALLY", lat: 17.559244, lng: 78.424057 },
    14: { name: "BEERAMMAGUDA-bus 15", lat: 17.506417, lng: 78.312155 },
    16: { name: "BHEL (LIG)", lat: 17.491243, lng: 78.306212 },
    18: { name: "BHEL Metro enclave(Beeramguda)", lat: 17.504276, lng: 78.313611 },
    19: { name: "BOLLARAM MAIN ROAD", lat: 17.553028, lng: 78.422350 },
    24: { name: "Bharat petrolbunk(pragathi Ngr)", lat: 17.509322, lng: 78.389473 },
    25: { name: "CALAVARY TEMPLE", lat: 17.496217, lng: 78.390408 },
    29: { name: "College Campus", lat: 17.444013, lng: 78.460487 },
    43: { name: "GODAVARI HOME", lat: 17.493785, lng: 78.400212 },
    44: { name: "GSM Mall(Madinaguda)", lat: 17.495839, lng: 78.343201 },
    47: { name: "Gokul Plots", lat: 17.490672, lng: 78.392113 },
    48: { name: "Greenland hotel", lat: 17.490144, lng: 78.397671 },
    54: { name: "I.G.Statue", lat: 17.450421, lng: 78.499902 },
    55: { name: "IDPL (NTR statue)", lat: 17.485012, lng: 78.446887 },
    56: { name: "ISNAPUR 'X' ROAD", lat: 17.547732, lng: 78.267005 },
    57: { name: "JEEDIMETLA BUS DEPO", lat: 17.517612, lng: 78.448721 },
    60: { name: "JUBLI HILLS CHECK POST", lat: 17.425236, lng: 78.424849 },
    61: { name: "KALIMANDIR", lat: 17.423804, lng: 78.431207 },
    63: { name: "KHAIRATHABAD X ROAD", lat: 17.414648, lng: 78.460228 },
    64: { name: "KING KOTI X ROAD", lat: 17.397426, lng: 78.485650 },
    68: { name: "KOTHAGUDA X ROAD", lat: 17.469921, lng: 78.373732 },
    69: { name: "KPHB 6TH PHASE( Telugu Aromas)", lat: 17.491854, lng: 78.396214 },
    70: { name: "KPHB 8th Phase (ANKUR HOSPITAL)", lat: 17.494051, lng: 78.397673 },
    72: { name: "KPHB TEMPLE BUSSTOP", lat: 17.493321, lng: 78.395201 },
    76: { name: "KUSHAY GUDA BUS DEPOT", lat: 17.479392, lng: 78.573123 },
    77: { name: "KUSHAY GUDA – CHARLLA PALLI 'X' ROAD", lat: 17.480912, lng: 78.575642 },
    79: { name: "LEVEN PHARMACY(pragathi ngr)", lat: 17.511243, lng: 78.386512 },
    80: { name: "LINGAMPALLY(vijetha)", lat: 17.496824, lng: 78.328911 },
    82: { name: "Lingampally (BHEL GATE)", lat: 17.498734, lng: 78.333412 },
    83: { name: "Lodha Apartment", lat: 17.497012, lng: 78.337671 },
    85: { name: "MADINAGUDA (MYHOME)", lat: 17.494672, lng: 78.344251 },
    87: { name: "MADINAGUDA(Deepthisrinagar)", lat: 17.493513, lng: 78.349612 },
    90: { name: "MASIDBANDA", lat: 17.452141, lng: 78.374913 },
    91: { name: "MEHADIPATNAM", lat: 17.396456, lng: 78.428629 },
    93: { name: "MIYAPUR ALLWYN COLONY 'X' ROAD", lat: 17.502213, lng: 78.378762 },
    96: { name: "MOOSAPET SIGNAL", lat: 17.463142, lng: 78.423041 },
    99: { name: "MUTHANGI", lat: 17.534761, lng: 78.299652 },
    100: { name: "Musharambagh", lat: 17.380642, lng: 78.515642 },
    105: { name: "Neredmet X Roads", lat: 17.478901, lng: 78.544802 },
    106: { name: "ODF (ending)", lat: 17.487142, lng: 78.352414 },
    109: { name: "PJR Statue(Jagathgiri Gutta)", lat: 17.502891, lng: 78.421112 },
    110: { name: "PRAGATHI NAGAR KAMAN", lat: 17.513201, lng: 78.399612 },
    113: { name: "Papi Reddy Nagar(Jagathgiri Gutta)", lat: 17.504021, lng: 78.419902 },
    114: { name: "QUTHBULLAPUR X ROAD", lat: 17.504771, lng: 78.438612 },
    117: { name: "RAMANTHAAPUR", lat: 17.406721, lng: 78.540121 },
    118: { name: "REHMATH NAGAR", lat: 17.419501, lng: 78.426612 },
    122: { name: "SAGAR 'X' ROAD", lat: 17.355121, lng: 78.560312 },
    124: { name: "SANATH NAGAR - CHALLA APARTMENTS", lat: 17.454721, lng: 78.441902 },
    125: { name: "SANGAREDDY X ROAD", lat: 17.522041, lng: 78.257212 },
    130: { name: "SUCHITHRA", lat: 17.544901, lng: 78.478512 },
    133: { name: "Sangeeth( Iskon temple)", lat: 17.439821, lng: 78.497612 },
    136: { name: "Suncity", lat: 17.357201, lng: 78.399802 },
    137: { name: "TIRUMALGIRI", lat: 17.478821, lng: 78.525901 },
    140: { name: "Trends(Beeramguda)", lat: 17.506712, lng: 78.310512 },
    141: { name: "UPPAL depot", lat: 17.402211, lng: 78.559201 },
    142: { name: "USHA MULLAPUDI ARCH", lat: 17.508221, lng: 78.480612 },
    143: { name: "V V NAGAR ARCH", lat: 17.501301, lng: 78.481912 },
    144: { name: "VASANTH NAGAR BUS STOP", lat: 17.494101, lng: 78.489612 },
    145: { name: "VENKATAPURAM MAIN ROAD", lat: 17.515921, lng: 78.509312 },
    148: { name: "Y JUNCTION & KUKATPALLY METRO", lat: 17.493721, lng: 78.402312 },
    150: { name: "YOUSUF GUDA CHECKPOST", lat: 17.438701, lng: 78.439812 },
    151: { name: "YSR STATUE (AYYAPPA SOCIETY)", lat: 17.448921, lng: 78.398212 },
    152: { name: "agra sweets gajularamaram", lat: 17.532501, lng: 78.423412 },
    153: { name: "astalakshmi arch", lat: 17.467312, lng: 78.382512 },
    154: { name: "chef bakers(pragathi nagar)", lat: 17.510221, lng: 78.388412 },
    155: { name: "cococola", lat: 17.489712, lng: 78.395512 },
    156: { name: "elephant circle", lat: 17.450212, lng: 78.395812 },
    157: { name: "kakatiya hills", lat: 17.4443981, lng: 78.4006274 }
  };

  // Connection pairs
  const connections = [
    [1, 24], [1, 79], [1, 93], [1, 110], [1, 154],
    [4, 7], [4, 29], [4, 55], [4, 57], [4, 76], [4, 109], [4, 114], [4, 124], [4, 142], [4, 143], [4, 144],
    [7, 19], [7, 43], [7, 55], [7, 57], [7, 109], [7, 113], [7, 114], [7, 148], [7, 152],
    [10, 19], [10, 57], [10, 110], [10, 113], [10, 130], [10, 152],
    [14, 16], [14, 18], [14, 56], [14, 80], [14, 82], [14, 99], [14, 125], [14, 140],
    [16, 18], [16, 80], [16, 82], [16, 99], [16, 125], [16, 140],
    [18, 56], [18, 80], [18, 82], [18, 99], [18, 140],
    [19, 57], [19, 110], [19, 113], [19, 152],
    [24, 79], [24, 93], [24, 110], [24, 154],
    [25, 47], [25, 69], [25, 70], [25, 72], [25, 93], [25, 155],
    [29, 54], [29, 55], [29, 60], [29, 61], [29, 63], [29, 64], [29, 91], [29, 96], [29, 114], [29, 118], [29, 124], [29, 133], [29, 142], [29, 143], [29, 144], [29, 150], [29, 151], [29, 156], [29, 157],
    [43, 48], [43, 57], [43, 69], [43, 70], [43, 72], [43, 109], [43, 113], [43, 148],
    [44, 80], [44, 82], [44, 83], [44, 85], [44, 87], [44, 106],
    [47, 48], [47, 68], [47, 69], [47, 72], [47, 153], [47, 155],
    [48, 57], [48, 69], [48, 70], [48, 72], [48, 148], [48, 155],
    [54, 63], [54, 64], [54, 76], [54, 77], [54, 105], [54, 117], [54, 122], [54, 133], [54, 137], [54, 141], [54, 144],
    [55, 57], [55, 76], [55, 109], [55, 114], [55, 124], [55, 143],
    [56, 99], [56, 125], [56, 140],
    [57, 69], [57, 70], [57, 72], [57, 109], [57, 110], [57, 113], [57, 114], [57, 130], [57, 142], [57, 143], [57, 144], [57, 148], [57, 152],
    [60, 61], [60, 91], [60, 118], [60, 136], [60, 141], [60, 150], [60, 157],
    [61, 63], [61, 91], [61, 118], [61, 124], [61, 136], [61, 141], [61, 150],
    [63, 64], [63, 76], [63, 91], [63, 100], [63, 118], [63, 133], [63, 136], [63, 141], [63, 150],
    [64, 76], [64, 100], [64, 117], [64, 122], [64, 133], [64, 141],
    [68, 90], [68, 106], [68, 153], [68, 155], [68, 156],
    [69, 70], [69, 72], [69, 148], [69, 155],
    [70, 72], [70, 110], [70, 148], [70, 155],
    [72, 148], [72, 155],
    [76, 77], [76, 100], [76, 105], [76, 114], [76, 117], [76, 122], [76, 124], [76, 130], [76, 133], [76, 137], [76, 142], [76, 143], [76, 144], [76, 145], [76, 150],
    [77, 105], [77, 117], [77, 137], [77, 141], [77, 145],
    [79, 93], [79, 110], [79, 154],
    [80, 82], [80, 83], [80, 85], [80, 140],
    [82, 83], [82, 85], [82, 87], [82, 106], [82, 140],
    [83, 85], [83, 87], [83, 106],
    [85, 87], [85, 106],
    [87, 106],
    [90, 151], [90, 153], [90, 156], [90, 157],
    [91, 118], [91, 136], [91, 141], [91, 150],
    [93, 154],
    [96, 124], [96, 150], [96, 151], [96, 156], [96, 157],
    [99, 125], [99, 140],
    [100, 117], [100, 122], [100, 133], [100, 141],
    [105, 137], [105, 141], [105, 144], [105, 145],
    [109, 113], [109, 114], [109, 148], [109, 152],
    [110, 154],
    [113, 114], [113, 148], [113, 152],
    [117, 122], [117, 133], [117, 141],
    [118, 136], [118, 141], [118, 150],
    [122, 133], [122, 141],
    [124, 141], [124, 150],
    [125, 140],
    [130, 142], [130, 143], [130, 144], [130, 145],
    [133, 137], [133, 141],
    [137, 141], [137, 144], [137, 145],
    [141, 142], [141, 143], [141, 144], [141, 145], [141, 150],
    [142, 143], [142, 144], [142, 145],
    [143, 144], [143, 145],
    [144, 145],
    [151, 153], [151, 156], [151, 157],
    [153, 156], [153, 157],
    [156, 157]
  ];

  const [searchTerm, setSearchTerm] = useState('');
  const [selectedPairs, setSelectedPairs] = useState([]);
  const [showAll, setShowAll] = useState(false);

  // Haversine distance calculation
  const calculateDistance = (lat1, lng1, lat2, lng2) => {
    const R = 6371; // Earth's radius in km
    const dLat = (lat2 - lat1) * Math.PI / 180;
    const dLng = (lng2 - lng1) * Math.PI / 180;
    const a = 
      Math.sin(dLat/2) * Math.sin(dLat/2) +
      Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) * 
      Math.sin(dLng/2) * Math.sin(dLng/2);
    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
    return R * c;
  };

  // Calculate bus travel time
  const calculateBusTime = (distance) => {
    // For Hyderabad RTC college buses:
    // - Average speed: 18 km/h (accounting for traffic, stops, signals)
    // - Add 1 minute per km for bus stops and boarding time
    // - Minimum 5 minutes for very short distances
    
    const baseTime = (distance / 18) * 60; // Base travel time in minutes
    const stopTime = distance * 1; // 1 minute per km for stops
    const totalTime = Math.max(baseTime + stopTime, 5);
    
    return Math.round(totalTime);
  };

  // Calculate travel times for all pairs
  const travelTimes = useMemo(() => {
    return connections.map(([id1, id2]) => {
      const loc1 = locations[id1];
      const loc2 = locations[id2];
      const distance = calculateDistance(loc1.lat, loc1.lng, loc2.lat, loc2.lng);
      const time = calculateBusTime(distance);
      
      return {
        id1,
        id2,
        name1: loc1.name,
        name2: loc2.name,
        distance: distance.toFixed(2),
        time
      };
    });
  }, []);

  // Filter results based on search
  const filteredResults = useMemo(() => {
    if (!searchTerm) return showAll ? travelTimes : travelTimes.slice(0, 20);
    
    return travelTimes.filter(item => 
      item.name1.toLowerCase().includes(searchTerm.toLowerCase()) ||
      item.name2.toLowerCase().includes(searchTerm.toLowerCase())
    );
  }, [searchTerm, travelTimes, showAll]);

  const totalPairs = travelTimes.length;
  const avgTime = Math.round(travelTimes.reduce((sum, item) => sum + item.time, 0) / totalPairs);

  return (
    <div className="max-w-6xl mx-auto p-6 bg-white">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-800 mb-2 flex items-center gap-2">
          <Bus className="text-blue-600" />
          Hyderabad Bus Travel Time Calculator
        </h1>
        <p className="text-gray-600">RTC College Bus travel times between locations in Hyderabad</p>
      </div>

      {/* Summary Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
        <div className="bg-blue-50 p-4 rounded-lg">
          <div className="flex items-center gap-2">
            <MapPin className="text-blue-600" size={20} />
            <span className="text-blue-800 font-semibold">Total Routes</span>
          </div>
          <div className="text-2xl font-bold text-blue-900">{totalPairs}</div>
        </div>
        <div className="bg-green-50 p-4 rounded-lg">
          <div className="flex items-center gap-2">
            <Clock className="text-green-600" size={20} />
            <span className="text-green-800 font-semibold">Average Time</span>
          </div>
          <div className="text-2xl font-bold text-green-900">{avgTime} mins</div>
        </div>
        <div className="bg-orange-50 p-4 rounded-lg">
          <div className="flex items-center gap-2">
            <Bus className="text-orange-600" size={20} />
            <span className="text-orange-800 font-semibold">Bus Type</span>
          </div>
          <div className="text-lg font-semibold text-orange-900">RTC College</div>
        </div>
      </div>

      {/* Search */}
      <div className="mb-4">
        <input
          type="text"
          placeholder="Search locations..."
          value={searchTerm}
          onChange={(e) => setSearchTerm(e.target.value)}
          className="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
      </div>

      {/* Show All Toggle */}
      <div className="mb-4">
        <button
          onClick={() => setShowAll(!showAll)}
          className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
        >
          {showAll ? 'Show First 20' : `Show All ${totalPairs} Routes`}
        </button>
      </div>

      {/* Results */}
      <div className="bg-white rounded-lg shadow-lg overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700">From</th>
                <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700">To</th>
                <th className="px-4 py-3 text-center text-sm font-semibold text-gray-700">Distance (km)</th>
                <th className="px-4 py-3 text-center text-sm font-semibold text-gray-700">
                  <div className="flex items-center justify-center gap-1">
                    <Clock size={16} />
                    Time (mins)
                  </div>
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {filteredResults.map((item, index) => (
                <tr key={index} className="hover:bg-gray-50">
                  <td className="px-4 py-3 text-sm text-gray-900">{item.name1}</td>
                  <td className="px-4 py-3 text-sm text-gray-900">{item.name2}</td>
                  <td className="px-4 py-3 text-sm text-center text-gray-700">{item.distance}</td>
                  <td className="px-4 py-3 text-sm text-center">
                    <span className={`px-2 py-1 rounded-full text-xs font-semibold ${
                      item.time <= 15 ? 'bg-green-100 text-green-800' :
                      item.time <= 30 ? 'bg-yellow-100 text-yellow-800' :
                      'bg-red-100 text-red-800'
                    }`}>
                      {item.time} mins
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Methodology */}
      <div className="mt-6 p-4 bg-gray-50 rounded-lg">
        <h3 className="font-semibold text-gray-800 mb-2">Calculation Methodology</h3>
        <ul className="text-sm text-gray-600 space-y-1">
          <li>• Average bus speed: 18 km/h (typical for urban RTC buses with traffic and stops)</li>
          <li>• Additional time: 1 minute per km for bus stops and boarding</li>
          <li>• Minimum travel time: 5 minutes for very short distances</li>
          <li>• Distance calculated using Haversine formula (straight-line distance)</li>
          <li>• Times are estimates - actual travel may vary based on traffic, route, and schedule</li>
        </ul>
      </div>
    </div>
  );
};

export default BusTravelCalculator;
