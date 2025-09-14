#!/usr/bin/env python3
"""
Simplified Route 11 Analysis - No external dependencies
"""

from collections import Counter

# Student data from the CSV
student_data = [
    {"name": "PRATAPAGIRI SRI PREGNA SARMA", "halt": "GANESH NAGAR (CHINTAL)"},
    {"name": "Jangili Sri Ranga Jahnavi", "halt": "CHINTAL"},
    {"name": "Tandra Pooja Sresta", "halt": "GAJULARAMARAM"},
    {"name": "BANKAPALLI AKSHAYA", "halt": "GANESH NAGAR (CHINTAL)"},
    {"name": "Chigullarevu Chaitra Lakshmi", "halt": "LEVEN PHARMACY(pragathi ngr)"},
    {"name": "UPPU SAI MAHI VARSHITHA", "halt": "GANESH NAGAR (CHINTAL)"},
    {"name": "VADTHYA ANUSHA", "halt": "GAJULARAMARAM"},
    {"name": "Cherukumalli Nikhitha", "halt": "PRAGATI NAGAR"},
    {"name": "PENTA MOHANA", "halt": "elephant circle"},
    {"name": "Ganta Divya Sri", "halt": "agra sweets gajularamaram"},
    {"name": "Urjitha Parvathi Koppada", "halt": "LEVEN PHARMACY(pragathi ngr)"},
    {"name": "ADAPA KAVYA SREE", "halt": "agra sweets gajularamaram"},
    {"name": "DURGAPOLU SHRAVANI", "halt": "CHINTAL"},
    {"name": "BAILKAMMARA PRANITHA", "halt": "agra sweets gajularamaram"},
    {"name": "ALAMURU SAI SUCHARITHA", "halt": "CHINTAL"},
    {"name": "MULUKURU DHEDEEPYA KEERTHANA", "halt": "GANESH NAGAR (CHINTAL)"},
    {"name": "GORLA MADHAVI", "halt": "GAJULARAMARAM"},
    {"name": "GANGUMOLU KALYANI", "halt": "agra sweets gajularamaram"},
    {"name": "REDDIBATHUNI MEENAKSHI REDDY", "halt": "elephant circle"},
    {"name": "MURAPAKA HIRANMAI AKSHARA", "halt": "agra sweets gajularamaram"},
    {"name": "YEROLU SHERLY LEONA", "halt": "CHINTAL"},
    {"name": "ADAPA SREE VARSHITHA", "halt": "HMT Hills"},
    {"name": "VADDUL RAMYA", "halt": "GAJULARAMARAM"},
    {"name": "MEKALA SOWJANYA", "halt": "agra sweets gajularamaram"},
    {"name": "ABBURI NISHA CHOWDARY", "halt": "LEVEN PHARMACY(pragathi ngr)"},
    {"name": "KURUSETTI VENNELA", "halt": "agra sweets gajularamaram"},
    {"name": "DEVULAPALLI SHREYA KASHYAP", "halt": "elephant circle"},
    {"name": "JANGA AASHIKA", "halt": "HMT Hills"},
    {"name": "SAJJA PALLAVI SHRUTHI", "halt": "PRAGATI NAGAR"},
    {"name": "V. SHAKUNTALA", "halt": "CHINTAL"},
    {"name": "MANTRI HASINI", "halt": "GANESH NAGAR (CHINTAL)"},
    {"name": "MANGAPURAM VEEKSHA REDDY", "halt": "HMT Hills"},
    {"name": "BUDITHI SRI SAI MADHULALITHA", "halt": "GANESH NAGAR (CHINTAL)"},
    {"name": "AANANDHARAJ KIRUTHIKA", "halt": "GANESH NAGAR (CHINTAL)"},
    {"name": "D S K MANOGNYA", "halt": "GAJULARAMARAM"},
    {"name": "KSHEERASAGAR BASHITHA", "halt": "agra sweets gajularamaram"},
    {"name": "BOPPANA SRI NEHA", "halt": "LEVEN PHARMACY(pragathi ngr)"},
    {"name": "KATRAVULAPALI SANTOSHI NAGA SRUTHI", "halt": "kakatiya hills"},
    {"name": "KODALI PAVANI", "halt": "LEVEN PHARMACY(pragathi ngr)"},
    {"name": "Guduru Sri sai dhathri SRI SAI DHATHRI GUDURU", "halt": "Bharat petrolbunk(pragathi Ngr)"},
    {"name": "JAMI LEIGHNA", "halt": "HMT Hills"},
    {"name": "ADIFA SANIYA", "halt": "GAJULARAMARAM"},
    {"name": "MANTRAMURTHY SAI NEHAL", "halt": "elephant circle"},
    {"name": "Paturi Deekshitha Sai", "halt": "3 Monkeys circle (pragathi nagar)"},
    {"name": "Anshu Bonagiri", "halt": "GAJULARAMARAM"},
    {"name": "Maryam Fatima", "halt": "GAJULARAMARAM"},
    {"name": "KHANDAVALLI Pranathi", "halt": "elephant circle"},
    {"name": "Baddi Thanaswi", "halt": "GAJULARAMARAM"},
    {"name": "Sania Iqbal", "halt": "GAJULARAMARAM"},
    {"name": "Gadiraju Rishitha", "halt": "chef bakers(pragathi nagar)"},
    {"name": "JILLELA SRINIDHI", "halt": "GANESH NAGAR (CHINTAL)"}
]

# Bus route stops in order (from BVRITH to terminus)
route_stops = [
    "BVRITH",  # Starting point (College Campus)
    "nizampet",
    "HMT Hills",
    "Bharat petrolbunk(pragathi Ngr)",
    "samsung showroom",
    "PRAGATI NAGAR",
    "3 Monkeys circle (pragathi nagar)",
    "elephant circle",
    "kakatiya hills",
    "chef bakers(pragathi nagar)",
    "LEVEN PHARMACY(pragathi ngr)",
    "DEVENDRA NAGAR",
    "GAJULARAMARAM",
    "agra sweets gajularamaram",
    "USHA MULLAPUDI ARCH",
    "SHAPUR(WATERTANK)",
    "QUTHBULLAPUR X ROAD",
    "CHINTAL",
    "GANESH NAGAR (CHINTAL)"  # Terminus
]

def analyze_route():
    """Analyze Route 11 data"""
    
    # Count students per halt
    halt_counts = Counter([student['halt'] for student in student_data])
    
    print("=== BUS ROUTE 11 ANALYSIS ===\n")
    print(f"Total students: {len(student_data)}")
    print(f"Total route stops: {len(route_stops)}")
    print(f"Unique student halts: {len(halt_counts)}")
    
    print(f"\n=== ROUTE PATH (BVRITH → TERMINUS) ===")
    total_students_on_route = 0
    for i, stop in enumerate(route_stops):
        student_count = halt_counts.get(stop, 0)
        total_students_on_route += student_count
        status = "🚌" if student_count > 0 else "⚪"
        print(f"{i+1:2d}. {status} {stop:<35} ({student_count} students)")
    
    print(f"\n=== BUSIEST STOPS ===")
    for halt, count in halt_counts.most_common():
        if halt in route_stops:
            print(f"🎓 {halt:<35}: {count} students")
    
    print(f"\n=== ROUTE EFFICIENCY ===")
    print(f"Students served by this route: {total_students_on_route}")
    print(f"Route utilization: {total_students_on_route/len(student_data)*100:.1f}%")
    print(f"Active stops: {len([s for s in route_stops if halt_counts.get(s, 0) > 0])}/{len(route_stops)}")
    
    # Students not on this route
    students_not_on_route = [s for s in student_data if s['halt'] not in route_stops]
    if students_not_on_route:
        print(f"\n=== STUDENTS NOT ON ROUTE 11 ===")
        other_halts = Counter([s['halt'] for s in students_not_on_route])
        for halt, count in other_halts.most_common():
            print(f"❌ {halt:<35}: {count} students")

if __name__ == "__main__":
    analyze_route()
