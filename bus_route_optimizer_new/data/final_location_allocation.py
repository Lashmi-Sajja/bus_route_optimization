# Creating corrected Hyderabad route file by spatial clustering (15 routes) and ordering stops radially from the depot.
# The CSV content is taken from the user's message and parsed here.
# This code will:
# 1. Load the stops
# 2. Use KMeans (15 clusters) on lat/lon to form spatially contiguous groups
# 3. Choose depot as BACHUPALLY (id 9) and order stops in each cluster by increasing distance from depot
# 4. Save the resulting routes to /mnt/data/hyderabad_routes.csv and display a summary table

from io import StringIO
import pandas as pd
import numpy as np
from math import radians, sin, cos, sqrt, atan2
from sklearn.cluster import KMeans

csv_text = r"""id,name,latitude,longitude
1,3 Monkeys circle (pragathi nagar),17.5189,78.3964
2,AMEERPET,17.4375,78.4483
3,ANANDBAGH,17.4491,78.5463
4,"APHB Colony Arch,IDPL Cross Roads",17.4842,78.4511
5,AS RAO NAGAR,17.4792,78.5596
6,ASHOK NAGAR,17.4060,78.4863
7,Allwyn colony Phase 1(JAGATHGIRI GUTTA),17.5103,78.4132
8,Anutex,17.4230,78.5154
9,BACHUPALLY,17.5543,78.3635
10,BAHADOORPALLY,17.5917,78.4247
11,BALANAGAR(FEROZGUDA),17.4715,78.4490
12,BALKAMPET,17.4464,78.4447
13,BEERAMGUDA,17.5208,78.3160
14,BEERAMMAGUDA-bus 15,17.5246,78.3191
15,BHASHYAM SCHOOL,17.5059,78.3952
16,BHEL (LIG),17.4975,78.3076
17,BHEL MIG,17.4988,78.3064
18,BHEL Metro enclave(Beeramguda),17.5229,78.3172
19,BOLLARAM MAIN ROAD,17.5552,78.4079
20,BORABANDA,17.4582,78.4201
21,BOWENPALLY,17.4737,78.4781
22,BOWENPALLY MARKET,17.4756,78.4822
23,Banjara hills (Road no:12),17.4140,78.4344
24,Bharat petrolbunk(pragathi Ngr),17.5207,78.3948
25,CALAVARY TEMPLE,17.4439,78.4870
26,CHANDANAGAR,17.4932,78.3266
27,CHINTAL,17.4909,78.4488
28,CHIREC,17.4634,78.3591
29,College Campus,17.5450,78.5700
30,DAMMAIGUDA,17.5283,78.6100
31,DARGA,17.4202,78.3847
32,DILSUKHNAGAR,17.3685,78.5247
33,Dmart,17.4937,78.3271
34,EENADU COLONY,17.5286,78.4025
35,ERRAGADDA,17.4477,78.4367
36,ESI,17.4434,78.4369
37,Forum Mall,17.4468,78.3774
38,GACHIBOWLI,17.4401,78.3489
39,GAJULARAMARAM,17.5228,78.4345
40,GANDHI NAGAR(IDPL),17.4846,78.4523
41,GANESH NAGAR (CHINTAL),17.4965,78.4520
42,GANGARAM,17.4960,78.3320
43,GODAVARI HOME,17.4935,78.3262
44,GSM Mall(Madinaguda),17.4939,78.3335
45,Girinagar(IDPL),17.4856,78.4539
46,Godavari cuts(Ayyappa society),17.4483,78.3810
47,Gokul Plots,17.4924,78.3909
48,Greenland hotel,17.4930,78.3986
49,HAFEEZPET,17.4936,78.3568
50,HAL,17.4496,78.3811
51,HMT Hills,17.5016,78.3907
52,HUDA PARK,17.5034,78.4010
53,HYDERNAGAR,17.5119,78.3944
54,I.G.Statue,17.4007,78.4866
55,IDPL (NTR statue),17.4873,78.4527
56,ISNAPUR ‘X’ ROAD,17.5611,78.2648
57,JEEDIMETLA BUS DEPO,17.5176,78.4602
58,JNTU,17.4933,78.3915
59,JP NAGAR,17.5000,78.4200
60,JUBLI HILLS CHECK POST,17.4235,78.4205
61,KALIMANDIR,17.3902,78.4721
62,KALYAN NAGAR,17.4469,78.4967
63,KHAIRATHABAD X ROAD,17.4124,78.4600
64,KING KOTI X ROAD,17.4004,78.4878
65,KOMPALLY,17.5377,78.4912
66,KONDAPUR,17.4584,78.3729
67,KONDAPUR -RTO,17.4573,78.3672
68,KOTHAGUDA X ROAD,17.4695,78.3730
69,KPHB 6TH PHASE( Telugu Aromas),17.4944,78.3998
70,KPHB 8th Phase (ANKUR HOSPITAL),17.5022,78.3964
71,KPHB 9 PHASE,17.5047,78.3936
72,KPHB TEMPLE BUSSTOP,17.4948,78.4025
73,KRISHNA NAGAR,17.4137,78.4350
74,KS Bakers,17.4926,78.3920
75,KUKATPALLY,17.4922,78.3996
76,KUSHAY GUDA BUS DEPOT,17.4849,78.5618
77,KUSHAY GUDA – CHARLLA PALLI ‘X’ ROAD,17.4940,78.5733
78,L.B.Nagar,17.3550,78.5521
79,LEVEN PHARMACY(pragathi ngr),17.5169,78.3985
80,LINGAMPALLY(vijetha),17.4984,78.3193
81,Lakdawala,17.5002,78.3070
82,Lingampally (BHEL GATE),17.4947,78.3210
83,Lodha Apartment,17.4549,78.3792
84,MADINAGUDA,17.4931,78.3332
85,MADINAGUDA (MYHOME),17.4955,78.3337
86,MADINAGUDA (Mythrinagar),17.4922,78.3355
87,MADINAGUDA(Deepthisrinagar),17.4907,78.3358
88,MALAYSIAN TOWNSHIP,17.4973,78.3577
89,MALKAJGIRI,17.4562,78.5370
90,MASIDBANDA,17.4744,78.3651
91,MEHADIPATNAM,17.3950,78.4401
92,MIYAPUR,17.4933,78.3635
93,MIYAPUR ALLWYN COLONY ‘X’ ROAD,17.5009,78.3762
94,MIYAPUR X ROAD,17.4930,78.3694
95,MONTESSORI SCHOOL,17.5011,78.3198
96,MOOSAPET SIGNAL,17.4635,78.4232
97,MOTI NAGAR,17.4569,78.4208
98,MOULALI,17.4560,78.5646
99,MUTHANGI,17.5696,78.2620
100,Musharambagh,17.3846,78.5134
101,NAGARAM,17.5187,78.6110
102,NARAYANAGUDA,17.3990,78.4865
103,NCL NORTH,17.5722,78.3997
104,NIZAMPET X ROAD,17.5271,78.3848
105,Neredmet X Roads,17.4656,78.5551
106,ODF (ending),17.5100,78.3990
107,OLD ALWAL,17.5097,78.5132
108,PATANCHERU,17.5315,78.2645
109,PJR Statue(Jagathgiri Gutta),17.5060,78.4082
110,PRAGATHI NAGAR KAMAN,17.5202,78.3955
111,PRAGATI NAGAR,17.5184,78.3979
112,PUNJAGUTTA,17.4239,78.4524
113,Papi Reddy Nagar(Jagathgiri Gutta),17.5081,78.4072
114,QUTHBULLAPUR X ROAD,17.5172,78.4518
115,R C PURAM,17.5311,78.3074
116,RADHIKA,17.4648,78.5453
117,RAMANTHAAPUR,17.4014,78.5450
118,REHMATH NAGAR,17.4312,78.4143
119,RTC X ROAD,17.4064,78.4906
120,Rainbow vistas,17.4936,78.3882
121,Ramnagar,17.4067,78.5045
122,SAGAR ‘X’ ROAD,17.3525,78.5526
123,SANATH NAGAR,17.4566,78.4455
124,SANATH NAGAR - CHALLA APARTMENTS,17.4549,78.4441
125,SANGAREDDY X ROAD,17.6143,78.0812
126,SECRETARIAT,17.4149,78.4669
127,SHAPUR VEGETABLE MARKET,17.5292,78.4481
128,SHIVAM ROAD,17.4071,78.5110
129,SR NAGAR,17.4429,78.4489
130,SUCHITHRA,17.5258,78.4783
131,SURARAM COLONY MAIN ROAD,17.5280,78.4568
132,Sangareddy,17.6150,78.0815
133,Sangeeth( Iskon temple),17.4364,78.5018
134,"Sanjaypuri Colony,JAGADGIRIGUTTA",17.5072,78.4091
135,St. Anns school,17.4144,78.4340
136,Suncity,17.3533,78.4014
137,TIRUMALGIRI,17.4773,78.5100
138,Tarnaka,17.4295,78.5323
139,Tolichowki bus stop,17.3987,78.4239
140,Trends(Beeramguda),17.5242,78.3184
141,UPPAL depot,17.4039,78.5597
142,USHA MULLAPUDI ARCH,17.5159,78.4505
143,V V NAGAR ARCH,17.4789,78.4508
144,VASANTH NAGAR BUS STOP,17.5001,78.4065
145,VENKATAPURAM MAIN ROAD,17.5186,78.5178
146,Vani nagar,17.4762,78.5284
147,Vijetha (Beeramguda),17.5227,78.3170
148,Y JUNCTION & KUKATPALLY METRO,17.4937,78.3994
149,YASHODA HOSPITALS,17.4381,78.4486
150,YOUSUF GUDA CHECKPOST,17.4359,78.4296
151,YSR STATUE (AYYAPPA SOCIETY),17.4507,78.3815
152,agra sweets gajularamaram,17.5235,78.4317
153,astalakshmi arch,17.4490,78.3800
154,chef bakers(pragathi nagar),17.5197,78.3962
155,cococola,17.4930,78.4032
156,elephant circle,17.5172,78.3975
157,kakatiya hills,17.4487,78.3792
"""

df = pd.read_csv(StringIO(csv_text))

# choose depot as BACHUPALLY (id 9)
depot = df.loc[df['id']==9].iloc[0]
depot_coords = (depot['latitude'], depot['longitude'])

# Haversine distance
def haversine(lat1, lon1, lat2, lon2):
    R = 6371.0  # km
    rlat1, rlon1, rlat2, rlon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = rlat2 - rlat1
    dlon = rlon2 - rlon1
    a = sin(dlat/2)**2 + cos(rlat1)*cos(rlat2)*sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    return R * c

# Prepare coordinates for clustering (use latitude & longitude as features)
coords = df[['latitude','longitude']].values

# Use KMeans to create 15 spatial clusters
k = 15
kmeans = KMeans(n_clusters=k, random_state=0, n_init=10)
labels = kmeans.fit_predict(coords)
df['cluster'] = labels

# For route ordering, compute distance from depot and sort within each cluster by distance
df['dist_from_depot_km'] = df.apply(lambda r: haversine(depot_coords[0], depot_coords[1], r['latitude'], r['longitude']), axis=1)

routes = []
for c in sorted(df['cluster'].unique()):
    cluster_df = df[df['cluster']==c].copy()
    cluster_df = cluster_df.sort_values('dist_from_depot_km')  # closer to depot first (outbound)
    # assign route_id starting from 1
    route_id = int(c) + 1
    cluster_df['route_id'] = f'Route_{route_id}'
    # sequence number
    cluster_df['seq'] = range(1, len(cluster_df)+1)
    routes.append(cluster_df)

routes_df = pd.concat(routes, ignore_index=True)

# Reorder columns
out_df = routes_df[['route_id','seq','id','name','latitude','longitude','dist_from_depot_km']]
out_df = out_df.sort_values(['route_id','seq'])

# Save to CSV
out_path = '/mnt/data/hyderabad_routes.csv'
out_df.to_csv(out_path, index=False)

# Display a brief summary: number of stops per route
summary = out_df.groupby('route_id').agg(stops=('id','count'), mean_dist_km=('dist_from_depot_km','mean')).reset_index().sort_values('route_id')

import caas_jupyter_tools as tools; tools.display_dataframe_to_user("Hyderabad route assignments (sample)", out_df.head(200))

summary, out_path

