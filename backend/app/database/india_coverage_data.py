"""Expanded All-India district, department, and completed/ongoing project coverage data."""

from __future__ import annotations

# (state_code, district_name, slug, lgd_code, lat, lon, block_name, local_body_name, local_body_type)
EXTRA_DISTRICTS: list[tuple[str, str, str, str, float, float, str, str, str]] = [
    # Uttar Pradesh
    ("UP", "Agra", "agra", "0905", 27.1767, 78.0081, "Bichpuri Block", "Agra Municipal Corporation", "municipal_corporation"),
    ("UP", "Meerut", "meerut", "0906", 28.9845, 77.7064, "Rohta Block", "Meerut Municipal Corporation", "municipal_corporation"),
    ("UP", "Gorakhpur", "gorakhpur", "0907", 26.7606, 83.3732, "Chargawan Block", "Gorakhpur Municipal Corporation", "municipal_corporation"),
    ("UP", "Jhansi", "jhansi", "0908", 25.4484, 78.5685, "Babina Block", "Jhansi Municipal Corporation", "municipal_corporation"),
    ("UP", "Bareilly", "bareilly", "0909", 28.3670, 79.4304, "Bithari Chainpur Block", "Bareilly Municipal Corporation", "municipal_corporation"),
    # Maharashtra
    ("MH", "Thane", "thane", "2705", 19.2183, 72.9781, "Bhiwandi Taluka", "Thane Municipal Corporation", "municipal_corporation"),
    ("MH", "Chhatrapati Sambhajinagar", "chhatrapati-sambhajinagar", "2706", 19.8762, 75.3433, "Paithan Taluka", "Chhatrapati Sambhajinagar Municipal Corporation", "municipal_corporation"),
    ("MH", "Kolhapur", "kolhapur", "2707", 16.7050, 74.2433, "Karveer Taluka", "Kolhapur Municipal Corporation", "municipal_corporation"),
    ("MH", "Solapur", "solapur", "2708", 17.6599, 75.9064, "North Solapur Taluka", "Solapur Municipal Corporation", "municipal_corporation"),
    ("MH", "Amravati", "amravati", "2709", 20.9320, 77.7523, "Achalpur Taluka", "Amravati Municipal Corporation", "municipal_corporation"),
    # Bihar
    ("BR", "Bhagalpur", "bhagalpur", "1004", 25.2425, 86.9842, "Sabour Block", "Bhagalpur Municipal Corporation", "municipal_corporation"),
    ("BR", "Darbhanga", "darbhanga", "1005", 26.1542, 85.8918, "Bahadurpur Block", "Darbhanga Municipal Corporation", "municipal_corporation"),
    ("BR", "Purnia", "purnia", "1006", 25.7771, 87.4753, "Kasba Block", "Purnia Municipal Corporation", "municipal_corporation"),
    ("BR", "Nalanda", "nalanda", "1007", 25.1367, 85.4436, "Rajgir Block", "Bihar Sharif Municipal Corporation", "municipal_corporation"),
    # Odisha
    ("OD", "Puri", "puri", "2104", 19.8135, 85.8312, "Satyabadi Block", "Puri Municipality", "municipality"),
    ("OD", "Sambalpur", "sambalpur", "2105", 21.4669, 83.9812, "Dhankauda Block", "Sambalpur Municipal Corporation", "municipal_corporation"),
    ("OD", "Sundargarh", "sundargarh", "2106", 22.1167, 84.0306, "Lathikata Block", "Rourkela Municipal Corporation", "municipal_corporation"),
    ("OD", "Balasore", "balasore", "2107", 21.4934, 86.9135, "Remuna Block", "Balasore Municipality", "municipality"),
    # Tamil Nadu
    ("TN", "Tiruchirappalli", "tiruchirappalli", "3304", 10.7905, 78.7047, "Lalgudi Block", "Tiruchirappalli City Municipal Corporation", "municipal_corporation"),
    ("TN", "Salem", "salem", "3305", 11.6643, 78.1460, "Omalur Block", "Salem City Municipal Corporation", "municipal_corporation"),
    ("TN", "Tirunelveli", "tirunelveli", "3306", 8.7139, 77.7567, "Palayamkottai Block", "Tirunelveli Municipal Corporation", "municipal_corporation"),
    ("TN", "Vellore", "vellore", "3307", 12.9165, 79.1325, "Katpadi Block", "Vellore Municipal Corporation", "municipal_corporation"),
    # Karnataka
    ("KA", "Dakshina Kannada", "dakshina-kannada", "2903", 12.9141, 74.8560, "Bantwal Taluk", "Mangaluru City Corporation", "municipal_corporation"),
    ("KA", "Dharwad", "dharwad", "2904", 15.4589, 75.0078, "Kalghatgi Taluk", "Hubballi-Dharwad Municipal Corporation", "municipal_corporation"),
    ("KA", "Belagavi", "belagavi", "2905", 15.8497, 74.4977, "Gokak Taluk", "Belagavi City Corporation", "municipal_corporation"),
    ("KA", "Kalaburagi", "kalaburagi", "2906", 17.3297, 76.8343, "Aland Taluk", "Kalaburagi City Corporation", "municipal_corporation"),
    # Gujarat
    ("GJ", "Vadodara", "vadodara", "2403", 22.3072, 73.1812, "Savli Taluka", "Vadodara Municipal Corporation", "municipal_corporation"),
    ("GJ", "Rajkot", "rajkot", "2404", 22.3039, 70.8022, "Lodhika Taluka", "Rajkot Municipal Corporation", "municipal_corporation"),
    ("GJ", "Bhavnagar", "bhavnagar", "2405", 21.7645, 72.1519, "Sihor Taluka", "Bhavnagar Municipal Corporation", "municipal_corporation"),
    ("GJ", "Jamnagar", "jamnagar", "2406", 22.4707, 70.0577, "Dhrol Taluka", "Jamnagar Municipal Corporation", "municipal_corporation"),
    # Rajasthan
    ("RJ", "Jodhpur", "jodhpur", "0803", 26.2389, 73.0243, "Mandor Block", "Jodhpur Municipal Corporation", "municipal_corporation"),
    ("RJ", "Kota", "kota", "0804", 25.2138, 75.8648, "Ladpura Block", "Kota Municipal Corporation", "municipal_corporation"),
    ("RJ", "Bikaner", "bikaner", "0805", 28.0229, 73.3119, "Nokha Block", "Bikaner Municipal Corporation", "municipal_corporation"),
    ("RJ", "Ajmer", "ajmer", "0806", 26.4499, 74.6399, "Kishangarh Block", "Ajmer Municipal Corporation", "municipal_corporation"),
    # West Bengal
    ("WB", "Darjeeling", "darjeeling", "1903", 26.7271, 88.3953, "Matigara Block", "Siliguri Municipal Corporation", "municipal_corporation"),
    ("WB", "Purba Bardhaman", "purba-bardhaman", "1904", 23.2324, 87.8615, "Memari Block", "Bardhaman Municipality", "municipality"),
    ("WB", "North 24 Parganas", "north-24-parganas", "1905", 22.7160, 88.4900, "Barasat Block", "Bidhannagar Municipal Corporation", "municipal_corporation"),
    ("WB", "Malda", "malda", "1906", 25.0108, 88.1411, "English Bazar Block", "English Bazar Municipality", "municipality"),
    # Madhya Pradesh
    ("MP", "Jabalpur", "jabalpur", "2303", 23.1815, 79.9864, "Patan Block", "Jabalpur Municipal Corporation", "municipal_corporation"),
    ("MP", "Gwalior", "gwalior", "2304", 26.2183, 78.1828, "Morar Block", "Gwalior Municipal Corporation", "municipal_corporation"),
    ("MP", "Ujjain", "ujjain", "2305", 23.1765, 75.7885, "Ghatiya Block", "Ujjain Municipal Corporation", "municipal_corporation"),
    ("MP", "Rewa", "rewa", "2306", 24.5373, 81.3042, "Raipur Karchuliyan Block", "Rewa Municipal Corporation", "municipal_corporation"),
    # Telangana
    ("TS", "Nizamabad", "nizamabad", "3603", 18.6725, 78.0941, "Bodhan Mandal", "Nizamabad Municipal Corporation", "municipal_corporation"),
    ("TS", "Khammam", "khammam", "3604", 17.2473, 80.1514, "Madhira Mandal", "Khammam Municipal Corporation", "municipal_corporation"),
    ("TS", "Karimnagar", "karimnagar", "3605", 18.4386, 79.1288, "Huzurabad Mandal", "Karimnagar Municipal Corporation", "municipal_corporation"),
    # Andhra Pradesh
    ("AP", "NTR (Vijayawada)", "ntr-vijayawada", "2803", 16.5062, 80.6480, "Ibrahimpatnam Mandal", "Vijayawada Municipal Corporation", "municipal_corporation"),
    ("AP", "Tirupati", "tirupati", "2804", 13.6288, 79.4192, "Chandragiri Mandal", "Tirupati Municipal Corporation", "municipal_corporation"),
    ("AP", "Kurnool", "kurnool", "2805", 15.8281, 78.0373, "Adoni Mandal", "Kurnool Municipal Corporation", "municipal_corporation"),
    # Kerala
    ("KL", "Kozhikode", "kozhikode", "3203", 11.2588, 75.7804, "Kunnamangalam Block", "Kozhikode Municipal Corporation", "municipal_corporation"),
    ("KL", "Thrissur", "thrissur", "3204", 10.5276, 76.2144, "Ollukkara Block", "Thrissur Municipal Corporation", "municipal_corporation"),
    ("KL", "Kannur", "kannur", "3205", 11.8745, 75.3704, "Taliparamba Block", "Kannur Municipal Corporation", "municipal_corporation"),
    # Punjab
    ("PB", "Jalandhar", "jalandhar", "0303", 31.3260, 75.5762, "Nakodar Block", "Jalandhar Municipal Corporation", "municipal_corporation"),
    ("PB", "Patiala", "patiala", "0304", 30.3398, 76.3869, "Rajpura Block", "Patiala Municipal Corporation", "municipal_corporation"),
    ("PB", "Bathinda", "bathinda", "0305", 30.2110, 74.9455, "Talwandi Sabo Block", "Bathinda Municipal Corporation", "municipal_corporation"),
    # Haryana
    ("HR", "Hisar", "hisar", "0603", 29.1492, 75.7217, "Hansi Block", "Municipal Corporation Hisar", "municipal_corporation"),
    ("HR", "Karnal", "karnal", "0604", 29.6857, 76.9905, "Gharaunda Block", "Municipal Corporation Karnal", "municipal_corporation"),
    ("HR", "Ambala", "ambala", "0605", 30.3782, 76.7767, "Naraingarh Block", "Municipal Corporation Ambala", "municipal_corporation"),
    # Assam
    ("AS", "Jorhat", "jorhat", "1803", 26.7509, 94.2037, "Titabor Block", "Jorhat Municipal Board", "municipality"),
    ("AS", "Cachar", "cachar", "1804", 24.8333, 92.7789, "Silchar Block", "Silchar Municipal Corporation", "municipal_corporation"),
    ("AS", "Nagaon", "nagaon", "1805", 26.3464, 92.6840, "Kaliabor Block", "Nagaon Municipal Board", "municipality"),
    # Jharkhand
    ("JH", "Dhanbad", "dhanbad", "2002", 23.7957, 86.4304, "Govindpur Block", "Dhanbad Municipal Corporation", "municipal_corporation"),
    ("JH", "East Singhbhum", "east-singhbhum", "2003", 22.8046, 86.2029, "Golmuri-cum-Jugsalai Block", "Jamshedpur Notified Area Committee", "municipality"),
    ("JH", "Bokaro", "bokaro", "2004", 23.6693, 86.1511, "Chas Block", "Chas Municipal Corporation", "municipal_corporation"),
    ("JH", "Hazaribagh", "hazaribagh", "2005", 23.9925, 85.3637, "Barhi Block", "Hazaribagh Municipal Corporation", "municipal_corporation"),
    # Chhattisgarh
    ("CG", "Bilaspur", "bilaspur", "2202", 22.0797, 82.1409, "Takhatpur Block", "Bilaspur Municipal Corporation", "municipal_corporation"),
    ("CG", "Durg", "durg", "2203", 21.1904, 81.2849, "Patan Block", "Bhilai Municipal Corporation", "municipal_corporation"),
    ("CG", "Korba", "korba", "2204", 22.3595, 82.7501, "Katghora Block", "Korba Municipal Corporation", "municipal_corporation"),
    ("CG", "Bastar", "bastar", "2205", 19.0785, 82.0218, "Jagdalpur Block", "Jagdalpur Municipal Corporation", "municipal_corporation"),
    # Uttarakhand
    ("UK", "Haridwar", "haridwar", "0502", 29.9457, 78.1642, "Roorkee Block", "Haridwar Municipal Corporation", "municipal_corporation"),
    ("UK", "Nainital", "nainital", "0503", 29.2183, 79.5130, "Haldwani Block", "Haldwani Municipal Corporation", "municipal_corporation"),
    ("UK", "Udham Singh Nagar", "udham-singh-nagar", "0504", 28.9875, 79.4141, "Rudrapur Block", "Rudrapur Municipal Corporation", "municipal_corporation"),
    # Himachal Pradesh
    ("HP", "Kangra", "kangra", "0202", 32.2190, 76.3234, "Dharamshala Block", "Dharamshala Municipal Corporation", "municipal_corporation"),
    ("HP", "Mandi", "mandi", "0203", 31.7087, 76.9320, "Sadar Mandi Block", "Mandi Municipal Corporation", "municipal_corporation"),
    ("HP", "Solan", "solan", "0204", 30.9084, 77.0999, "Kandaghat Block", "Solan Municipal Corporation", "municipal_corporation"),
    # Jammu & Kashmir
    ("JK", "Jammu", "jammu", "0102", 32.7266, 74.8570, "RS Pura Block", "Jammu Municipal Corporation", "municipal_corporation"),
    ("JK", "Anantnag", "anantnag", "0103", 33.7311, 75.1487, "Pahalgam Block", "Anantnag Municipal Council", "municipality"),
    ("JK", "Baramulla", "baramulla", "0104", 34.2090, 74.3436, "Sopore Block", "Baramulla Municipal Council", "municipality"),
    # Delhi
    ("DL", "South Delhi", "south-delhi", "0702", 28.5245, 77.2066, "Saket Subdivision", "Municipal Corporation of Delhi (South)", "municipal_corporation"),
    ("DL", "East Delhi", "east-delhi", "0703", 28.6289, 77.2981, "Preet Vihar Subdivision", "Municipal Corporation of Delhi (East)", "municipal_corporation"),
    # Smaller States & UTs (multi-district expansion)
    ("GA", "South Goa", "south-goa", "3002", 15.2832, 73.9862, "Salcete Taluka", "Margao Municipal Council", "municipality"),
    ("AR", "Tawang", "tawang", "1202", 27.5860, 91.8594, "Lumla Block", "Tawang Town Committee", "municipality"),
    ("MN", "Thoubal", "thoubal", "1402", 24.6378, 93.9985, "Lilong Block", "Thoubal Municipal Council", "municipality"),
    ("ML", "West Garo Hills", "west-garo-hills", "1702", 25.5142, 90.2025, "Rongram Block", "Tura Municipal Board", "municipality"),
    ("MZ", "Lunglei", "lunglei", "1502", 22.8850, 92.7393, "Hnahthial Block", "Lunglei Town Council", "municipality"),
    ("NL", "Dimapur", "dimapur", "1302", 25.9091, 93.7266, "Chumoukedima Block", "Dimapur Municipal Council", "municipality"),
    ("SK", "Namchi", "namchi", "1102", 27.1670, 88.3639, "Jorethang Block", "Namchi Municipal Council", "municipality"),
    ("TR", "Gomati", "gomati", "1602", 23.5335, 91.4836, "Udaipur Block", "Udaipur Municipal Council", "municipality"),
    ("LA", "Kargil", "kargil", "3702", 34.5539, 76.1349, "Drass Block", "Municipal Committee Kargil", "municipality"),
    ("CH", "Manimajra Zone", "manimajra-zone", "0402", 30.7155, 76.8350, "Manimajra Block", "Chandigarh Smart Sub-Zone", "municipality"),
    ("PY", "Karaikal", "karaikal", "3402", 10.9254, 79.8380, "Thirunallar Commune", "Karaikal Municipality", "municipality"),
    ("AN", "Nicobar", "nicobar", "3502", 9.1566, 92.7850, "Car Nicobar Block", "Car Nicobar Village Council", "gram_panchayat"),
]

# (code, state, district, title, dept, scheme, src_key, lat, lon, status, phys, cr_base, ctr_idx, completion_date_iso)
# Notice strong representation of COMPLETED (100%) works across India as well as active & delayed projects!
EXTRA_PROJECTS: list[tuple[str, str, str, str, str, str, str, float, float, str, float, float, int, str | None]] = [
    # Completed Infrastructure & Rural Works across India
    ("JN-UP-2024-101", "UP", "Agra", "Agra Fatehabad Road Smart Corridor & Underground Cabling (Completed)", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 27.1600, 78.0420, "completed", 100.0, 142.0, 5, "2025-03-18"),
    ("JN-UP-2024-102", "UP", "Meerut", "Meerut Mawana Rural Piped Drinking Water Scheme (Completed)", "DDWS", "JJM-IN", "DATA_GOV_IN", 29.0120, 77.7850, "completed", 100.0, 68.0, 5, "2025-01-25"),
    ("JN-UP-2025-103", "UP", "Gorakhpur", "Gorakhpur Ramgarh Tal Sewerage Interception & STP", "UP-PWD", "AMRUT-2", "MUNICIPAL_OPEN_DATA", 26.7350, 83.4020, "in_progress", 71.0, 164.0, 5, None),
    ("JN-UP-2024-104", "UP", "Jhansi", "Jhansi Babina Solar Micro-Grid & PM SHRI Model School (Completed)", "MOE", "PM-SHRI", "DATA_GOV_IN", 25.2520, 78.4720, "completed", 100.0, 39.0, 5, "2025-02-14"),
    ("JN-UP-2025-105", "UP", "Bareilly", "Bareilly NH-24 Link Bridge & Stormwater Drain", "UP-PWD", "BMP-MORTH", "PAIMANA", 28.3480, 79.4520, "in_progress", 63.0, 118.0, 5, None),

    ("JN-MH-2024-101", "MH", "Thane", "Thane Ghodbunder Smart Transit & LED Corridor (Completed)", "MH-UDD", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 19.2420, 72.9710, "completed", 100.0, 176.0, 1, "2025-04-08"),
    ("JN-MH-2024-102", "MH", "Chhatrapati Sambhajinagar", "Paithan Jayakwadi Bulk Water Pipeline Phase I (Completed)", "MH-UDD", "AMRUT-2", "DATA_GOV_IN", 19.4820, 75.3820, "completed", 100.0, 198.0, 1, "2025-05-19"),
    ("JN-MH-2025-103", "MH", "Kolhapur", "Kolhapur Panchganga Riverfront Flood Protection & Drains", "MH-UDD", "AMRUT-2", "MUNICIPAL_OPEN_DATA", 16.7120, 74.2250, "in_progress", 66.0, 112.0, 1, None),
    ("JN-MH-2024-104", "MH", "Solapur", "Solapur Akkalkot Rural All-Weather Road Link (Completed)", "MORD", "PMGSY-III", "EGRAMSWARAJ", 17.5240, 76.2050, "completed", 100.0, 58.0, 1, "2024-12-20"),
    ("JN-MH-2025-105", "MH", "Amravati", "Amravati Achalpur Gram Panchayat Sanitation & Compost Units", "DDWS", "SBM-G", "EGRAMSWARAJ", 21.2580, 77.5120, "in_progress", 78.0, 34.0, 1, None),

    ("JN-BR-2024-101", "BR", "Bhagalpur", "Bhagalpur Sabour Smart Urban Drainage & Road Upgrade (Completed)", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 25.2380, 87.0350, "completed", 100.0, 94.0, 2, "2025-03-29"),
    ("JN-BR-2024-102", "BR", "Darbhanga", "Darbhanga Bahadurpur Rural Piped Water Cluster (Completed)", "DDWS", "JJM-IN", "DATA_GOV_IN", 26.1220, 85.9150, "completed", 100.0, 62.0, 2, "2025-02-10"),
    ("JN-BR-2025-103", "BR", "Purnia", "Purnia Kasba Rural Housing & Link Roads Package", "MORD", "PMAY-G", "EGRAMSWARAJ", 25.8520, 87.5240, "in_progress", 68.0, 76.0, 2, None),
    ("JN-BR-2024-104", "BR", "Nalanda", "Rajgir Heritage Solar Mobility & Water Supply Grid (Completed)", "BR-RWD", "AMRUT-2", "BIHAR_IFMS", 25.0280, 85.4190, "completed", 100.0, 85.0, 2, "2025-06-11"),

    ("JN-OD-2024-101", "OD", "Puri", "Puri Heritage Pilgrim Drainage & 24x7 Drink-from-Tap Grid (Completed)", "OD-WORKS", "AMRUT-2", "ODISHA_IFMS", 19.8050, 85.8180, "completed", 100.0, 154.0, 0, "2025-01-30"),
    ("JN-OD-2024-102", "OD", "Sambalpur", "Sambalpur Mahanadi River Intake & Water Treatment Plant (Completed)", "OD-WORKS", "OD-SHB-25", "ODISHA_IFMS", 21.4720, 83.9620, "completed", 100.0, 118.0, 0, "2025-04-15"),
    ("JN-OD-2024-103", "OD", "Sundargarh", "Rourkela Smart Command Center & Hockey Corridor Roads (Completed)", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 22.2604, 84.8536, "completed", 100.0, 165.0, 0, "2025-02-28"),
    ("JN-OD-2025-104", "OD", "Balasore", "Balasore Remuna Coastal Cyclone-Resilient Road Link", "OD-WORKS", "PMGSY-III", "EGRAMSWARAJ", 21.5220, 86.8850, "in_progress", 74.0, 66.0, 0, None),

    ("JN-TN-2024-101", "TN", "Tiruchirappalli", "Trichy Srirangam Heritage Underground Sewerage Phase I (Completed)", "TN-MAWS", "AMRUT-2", "MUNICIPAL_OPEN_DATA", 10.8580, 78.6920, "completed", 100.0, 138.0, 6, "2025-03-12"),
    ("JN-TN-2024-102", "TN", "Salem", "Salem Omalur Rural Tap Water & Overhead Tank Cluster (Completed)", "DDWS", "JJM-IN", "DATA_GOV_IN", 11.7410, 78.0460, "completed", 100.0, 79.0, 6, "2025-05-05"),
    ("JN-TN-2025-103", "TN", "Tirunelveli", "Tirunelveli Tamirabarani Riverfront Smart Boulevard", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 8.7280, 77.7320, "in_progress", 69.0, 108.0, 6, None),
    ("JN-TN-2024-104", "TN", "Vellore", "Vellore District Integrated Public Health Lab (Completed)", "MOHFW", "PM-ABHIM", "DATA_GOV_IN", 12.9280, 79.1420, "completed", 100.0, 46.0, 6, "2025-04-22"),

    ("JN-KA-2024-101", "KA", "Dakshina Kannada", "Mangaluru Coastal Stormwater Outfall & Smart Bus Bays (Completed)", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 12.8850, 74.8420, "completed", 100.0, 126.0, 3, "2025-03-04"),
    ("JN-KA-2024-102", "KA", "Dharwad", "Hubballi-Dharwad BRTS Smart Feeder & Water Grid (Completed)", "KA-PWD", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 15.3647, 75.1240, "completed", 100.0, 162.0, 3, "2025-02-18"),
    ("JN-KA-2025-103", "KA", "Belagavi", "Belagavi Gokak Canal Lining & Rural Road Link", "KA-PWD", "PMGSY-III", "EGRAMSWARAJ", 16.1680, 74.8240, "in_progress", 64.0, 88.0, 3, None),
    ("JN-KA-2024-104", "KA", "Kalaburagi", "Kalaburagi Rural Water Harvesting Ponds (MGNREGA Completed)", "MORD", "MGNREGA-IN", "EGRAMSWARAJ", 17.3450, 76.8120, "completed", 100.0, 42.0, 3, "2024-11-28"),

    ("JN-GJ-2024-101", "GJ", "Vadodara", "Vadodara Vishwamitri Flood Mitigation & Smart Command (Completed)", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 22.3120, 73.1750, "completed", 100.0, 152.0, 7, "2025-04-02"),
    ("JN-GJ-2024-102", "GJ", "Rajkot", "Rajkot Aji Dam Bulk Water Pumping & Smart Metering (Completed)", "GJ-WRD", "AMRUT-2", "DATA_GOV_IN", 22.2950, 70.8220, "completed", 100.0, 134.0, 7, "2025-01-19"),
    ("JN-GJ-2025-103", "GJ", "Bhavnagar", "Bhavnagar Sihor Rural Piped Water Augmentation", "DDWS", "JJM-IN", "DATA_GOV_IN", 21.7120, 71.9650, "in_progress", 73.0, 68.0, 7, None),
    ("JN-GJ-2024-104", "GJ", "Jamnagar", "Jamnagar Dhrol PM SHRI Smart Science Wing (Completed)", "MOE", "PM-SHRI", "DATA_GOV_IN", 22.5650, 70.4220, "completed", 100.0, 36.0, 7, "2025-02-09"),

    ("JN-RJ-2024-101", "RJ", "Jodhpur", "Jodhpur Mandor Solar-Powered Piped Water Grid (Completed)", "RJ-PHED", "JJM-IN", "DATA_GOV_IN", 26.3420, 73.0350, "completed", 100.0, 118.0, 8, "2025-03-21"),
    ("JN-RJ-2024-102", "RJ", "Kota", "Kota Chambal Riverfront Smart Drainage & Road Link (Completed)", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 25.1950, 75.8420, "completed", 100.0, 146.0, 8, "2025-05-14"),
    ("JN-RJ-2025-103", "RJ", "Bikaner", "Bikaner Nokha Desert Rural Road Connectivity", "MORD", "PMGSY-III", "EGRAMSWARAJ", 27.5620, 73.4720, "in_progress", 61.0, 72.0, 8, None),
    ("JN-RJ-2024-104", "RJ", "Ajmer", "Ajmer Ana Sagar Lake Ecological Sewerage Intercept (Completed)", "MOHUA", "AMRUT-2", "MUNICIPAL_OPEN_DATA", 26.4720, 74.6180, "completed", 100.0, 96.0, 8, "2025-01-12"),

    ("JN-WB-2024-101", "WB", "Darjeeling", "Siliguri Matigara Hill Arterial Road & Drainage (Completed)", "WB-PWRD", "PMGSY-III", "DATA_GOV_IN", 26.7180, 88.3750, "completed", 100.0, 88.0, 0, "2025-03-16"),
    ("JN-WB-2024-102", "WB", "Purba Bardhaman", "Bardhaman Memari Rural Tap Water Cluster (Completed)", "DDWS", "JJM-IN", "EGRAMSWARAJ", 23.1750, 88.1080, "completed", 100.0, 64.0, 0, "2025-04-25"),
    ("JN-WB-2025-103", "WB", "North 24 Parganas", "Bidhannagar Smart Water Metering & Stormwater Pump", "MOHUA", "AMRUT-2", "MUNICIPAL_OPEN_DATA", 22.5860, 88.4170, "in_progress", 67.0, 134.0, 0, None),
    ("JN-WB-2024-104", "WB", "Malda", "Malda English Bazar District Critical Care Block (Completed)", "MOHFW", "PM-ABHIM", "DATA_GOV_IN", 25.0040, 88.1480, "completed", 100.0, 54.0, 0, "2025-02-22"),

    ("JN-MP-2024-101", "MP", "Jabalpur", "Jabalpur Smart City Multi-Level Transit & LED Grid (Completed)", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 23.1680, 79.9420, "completed", 100.0, 114.0, 8, "2025-03-08"),
    ("JN-MP-2024-102", "MP", "Gwalior", "Gwalior Morar Rural Road & Culvert Upgradation (Completed)", "MORD", "PMGSY-III", "EGRAMSWARAJ", 26.2280, 78.2250, "completed", 100.0, 62.0, 8, "2024-12-18"),
    ("JN-MP-2025-103", "MP", "Ujjain", "Ujjain Kshipra Catchment Sewerage & Smart Ghats", "MP-UADD", "AMRUT-2", "MUNICIPAL_OPEN_DATA", 23.1820, 75.7680, "in_progress", 72.0, 138.0, 8, None),
    ("JN-MP-2024-104", "MP", "Rewa", "Rewa Solar-Pumped Gram Panchayat Water Network (Completed)", "DDWS", "JJM-IN", "EGRAMSWARAJ", 24.5480, 81.3210, "completed", 100.0, 56.0, 8, "2025-05-09"),

    ("JN-TS-2024-101", "TS", "Nizamabad", "Nizamabad Bodhan Rural Piped Water Supply (Completed)", "DDWS", "JJM-IN", "DATA_GOV_IN", 18.6620, 77.9020, "completed", 100.0, 74.0, 6, "2025-02-14"),
    ("JN-TS-2025-102", "TS", "Khammam", "Khammam Munneru Flood Embankment & Urban Drains", "TS-MAUD", "AMRUT-2", "MUNICIPAL_OPEN_DATA", 17.2450, 80.1450, "in_progress", 65.0, 98.0, 6, None),
    ("JN-TS-2024-103", "TS", "Karimnagar", "Karimnagar Smart Integrated Traffic & Drainage Grid (Completed)", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 18.4320, 79.1380, "completed", 100.0, 106.0, 6, "2025-04-11"),

    ("JN-AP-2024-101", "AP", "NTR (Vijayawada)", "Vijayawada Krishna Riverfront Stormwater & Water Mains (Completed)", "MOHUA", "AMRUT-2", "MUNICIPAL_OPEN_DATA", 16.5120, 80.6280, "completed", 100.0, 148.0, 6, "2025-03-27"),
    ("JN-AP-2024-102", "AP", "Tirupati", "Tirupati Smart Pilgrim Mobility & Solar Microgrid (Completed)", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 13.6350, 79.4250, "completed", 100.0, 128.0, 6, "2025-05-22"),
    ("JN-AP-2025-103", "AP", "Kurnool", "Kurnool Adoni Canal Lining & Rural Link Roads", "AP-WRD", "PMGSY-III", "EGRAMSWARAJ", 15.6280, 77.2750, "in_progress", 58.0, 92.0, 6, None),

    ("JN-KL-2024-101", "KL", "Kozhikode", "Kozhikode Coastal Waste Management & Smart Streets (Completed)", "KL-PWD", "SBM-G", "EGRAMSWARAJ", 11.2620, 75.7740, "completed", 100.0, 64.0, 3, "2025-01-24"),
    ("JN-KL-2024-102", "KL", "Thrissur", "Thrissur Ollukkara Bulk Drinking Water Upgrade (Completed)", "DDWS", "JJM-IN", "DATA_GOV_IN", 10.5420, 76.2520, "completed", 100.0, 82.0, 3, "2025-04-18"),
    ("JN-KL-2025-103", "KL", "Kannur", "Kannur Coastal Highway Culverts & Bridge Approach", "KL-PWD", "BMP-MORTH", "PAIMANA", 11.8820, 75.3820, "delayed", 49.0, 118.0, 3, None),

    ("JN-PB-2024-101", "PB", "Jalandhar", "Jalandhar Smart Storm Drainage & Solar Streetlights (Completed)", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 31.3210, 75.5820, "completed", 100.0, 96.0, 4, "2025-02-26"),
    ("JN-PB-2024-102", "PB", "Patiala", "Patiala Rajpura Rural Mandi Road Package (Completed)", "PB-PWD", "PMGSY-III", "EGRAMSWARAJ", 30.4820, 76.5920, "completed", 100.0, 66.0, 4, "2025-03-19"),
    ("JN-PB-2025-103", "PB", "Bathinda", "Bathinda Talwandi Sabo Canal Water Treatment Plant", "PB-PWD", "AMRUT-2", "DATA_GOV_IN", 29.9850, 75.0850, "in_progress", 71.0, 84.0, 4, None),

    ("JN-HR-2024-101", "HR", "Hisar", "Hisar Hansi Rural Water Conservation & Check Dams (Completed)", "MORD", "MGNREGA-IN", "EGRAMSWARAJ", 29.1020, 75.9620, "completed", 100.0, 48.0, 4, "2025-01-15"),
    ("JN-HR-2024-102", "HR", "Karnal", "Karnal Integrated Command Center & Smart Roads (Completed)", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 29.6920, 76.9820, "completed", 100.0, 112.0, 4, "2025-04-28"),
    ("JN-HR-2025-103", "HR", "Ambala", "Ambala Naraingarh PM SHRI School & Rural Link Road", "MOE", "PM-SHRI", "DATA_GOV_IN", 30.4720, 77.1250, "in_progress", 68.0, 44.0, 4, None),

    ("JN-AS-2024-101", "AS", "Jorhat", "Jorhat Titabor Rural Piped Water Cluster (Completed)", "DDWS", "JJM-IN", "EGRAMSWARAJ", 26.5920, 94.1920, "completed", 100.0, 58.0, 9, "2025-02-11"),
    ("JN-AS-2025-102", "AS", "Cachar", "Silchar Barak Flood-Resilient Urban Drainage Grid", "AS-PWRD", "NESIDS", "PAIMANA", 24.8280, 92.7850, "in_progress", 56.0, 124.0, 9, None),
    ("JN-AS-2024-103", "AS", "Nagaon", "Nagaon Kaliabor All-Weather Rural Road Link (Completed)", "MORD", "PMGSY-III", "EGRAMSWARAJ", 26.5420, 92.9520, "completed", 100.0, 62.0, 9, "2025-03-31"),

    ("JN-JH-2024-101", "JH", "Dhanbad", "Dhanbad Govindpur Rural Piped Water Network (Completed)", "DDWS", "JJM-IN", "DATA_GOV_IN", 23.8350, 86.5220, "completed", 100.0, 74.0, 2, "2025-02-05"),
    ("JN-JH-2025-102", "JH", "East Singhbhum", "Jamshedpur Urban Sewerage & Stormwater Outfall", "MOHUA", "AMRUT-2", "MUNICIPAL_OPEN_DATA", 22.8010, 86.1920, "in_progress", 64.0, 112.0, 2, None),
    ("JN-JH-2024-103", "JH", "Bokaro", "Bokaro Chas PM SHRI Smart Science Block (Completed)", "MOE", "PM-SHRI", "DATA_GOV_IN", 23.6350, 86.1680, "completed", 100.0, 38.0, 2, "2025-03-14"),
    ("JN-JH-2025-104", "JH", "Hazaribagh", "Hazaribagh Barhi Rural Housing & Link Roads", "MORD", "PMAY-G", "EGRAMSWARAJ", 24.2980, 85.4150, "in_progress", 61.0, 56.0, 2, None),

    ("JN-CG-2024-101", "CG", "Bilaspur", "Bilaspur Arpa Riverfront Smart Corridor (Completed)", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 22.0850, 82.1480, "completed", 100.0, 94.0, 0, "2025-04-04"),
    ("JN-CG-2024-102", "CG", "Durg", "Bhilai-Durg Regional Bulk Water Supply Grid (Completed)", "MOHUA", "AMRUT-2", "DATA_GOV_IN", 21.1980, 81.3250, "completed", 100.0, 126.0, 0, "2025-01-27"),
    ("JN-CG-2025-103", "CG", "Korba", "Korba Katghora Rural Sanitation & Waste Cluster", "DDWS", "SBM-G", "EGRAMSWARAJ", 22.5020, 82.5480, "in_progress", 73.0, 44.0, 0, None),
    ("JN-CG-2024-104", "CG", "Bastar", "Jagdalpur District Hospital Critical Care Block (Completed)", "MOHFW", "PM-ABHIM", "DATA_GOV_IN", 19.0720, 82.0320, "completed", 100.0, 62.0, 0, "2025-05-01"),

    ("JN-UK-2024-101", "UK", "Haridwar", "Haridwar Roorkee Ganga Ghat Sewerage & STP Upgrade (Completed)", "MOHUA", "AMRUT-2", "DATA_GOV_IN", 29.8540, 77.8880, "completed", 100.0, 108.0, 4, "2025-02-20"),
    ("JN-UK-2025-102", "UK", "Nainital", "Haldwani Hill Slope Stabilization & Drainage", "MORTH", "BMP-MORTH", "PAIMANA", 29.2220, 79.5210, "in_progress", 62.0, 86.0, 4, None),
    ("JN-UK-2024-103", "UK", "Udham Singh Nagar", "Rudrapur Rural Road & Mandi Access Package (Completed)", "MORD", "PMGSY-III", "EGRAMSWARAJ", 28.9820, 79.4050, "completed", 100.0, 52.0, 4, "2025-03-11"),

    ("JN-HP-2024-101", "HP", "Kangra", "Dharamshala Smart Underground Utilities & Solar Roads (Completed)", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 32.2150, 76.3190, "completed", 100.0, 84.0, 4, "2025-04-09"),
    ("JN-HP-2025-102", "HP", "Mandi", "Mandi Beas Slope Protection & Rural Water Grid", "DDWS", "JJM-IN", "DATA_GOV_IN", 31.7120, 76.9250, "in_progress", 66.0, 58.0, 4, None),
    ("JN-HP-2024-103", "HP", "Solan", "Solan Kandaghat PM SHRI Model School Wing (Completed)", "MOE", "PM-SHRI", "DATA_GOV_IN", 30.9680, 77.1050, "completed", 100.0, 32.0, 4, "2025-01-18"),

    ("JN-JK-2024-101", "JK", "Jammu", "Jammu Tawi Riverfront Smart Lighting & Drainage (Completed)", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 32.7180, 74.8620, "completed", 100.0, 122.0, 4, "2025-03-24"),
    ("JN-JK-2025-102", "JK", "Anantnag", "Anantnag Pahalgam Winter-Proof Rural Water Cluster", "DDWS", "JJM-IN", "DATA_GOV_IN", 33.8920, 75.2350, "in_progress", 59.0, 64.0, 4, None),
    ("JN-JK-2024-103", "JK", "Baramulla", "Baramulla Sopore Rural Link Road Package (Completed)", "MORD", "PMGSY-III", "EGRAMSWARAJ", 34.2980, 74.4680, "completed", 100.0, 58.0, 4, "2024-12-28"),

    ("JN-DL-2024-101", "DL", "South Delhi", "Saket-Mehrauli Stormwater Retention & Smart Lighting (Completed)", "DL-PWD", "AMRUT-2", "MUNICIPAL_OPEN_DATA", 28.5280, 77.2120, "completed", 100.0, 92.0, 4, "2025-02-15"),
    ("JN-DL-2025-102", "DL", "East Delhi", "Preet Vihar Integrated District Health Diagnostics Hub", "MOHFW", "PM-ABHIM", "DATA_GOV_IN", 28.6360, 77.2950, "in_progress", 77.0, 68.0, 4, None),

    # Smaller States & UTs (Completed + Ongoing multi-district works)
    ("JN-GA-2024-101", "GA", "South Goa", "Margao Salcete Coastal Sewerage & Waste Unit (Completed)", "MOHUA", "SBM-G", "EGRAMSWARAJ", 15.2760, 73.9620, "completed", 100.0, 44.0, 1, "2025-03-02"),
    ("JN-AR-2024-101", "AR", "Tawang", "Tawang Lumla Solar-Heated School & Road Access (Completed)", "MORD", "NESIDS", "PAIMANA", 27.5420, 91.7450, "completed", 100.0, 52.0, 9, "2025-01-29"),
    ("JN-MN-2024-101", "MN", "Thoubal", "Thoubal Lilong Rural Piped Water Grid (Completed)", "DDWS", "JJM-IN", "EGRAMSWARAJ", 24.6720, 93.9650, "completed", 100.0, 38.0, 9, "2025-02-24"),
    ("JN-ML-2024-101", "ML", "West Garo Hills", "Tura Rongram Spring Conservation & Rural Road (Completed)", "MORD", "PMGSY-III", "EGRAMSWARAJ", 25.5350, 90.2280, "completed", 100.0, 46.0, 9, "2025-03-10"),
    ("JN-MZ-2024-101", "MZ", "Lunglei", "Lunglei Hnahthial Rainwater Harvesting & Tank Cluster (Completed)", "DDWS", "JJM-IN", "EGRAMSWARAJ", 22.9120, 92.7520, "completed", 100.0, 34.0, 9, "2025-04-06"),
    ("JN-NL-2024-101", "NL", "Dimapur", "Dimapur Chumoukedima Urban Water & Drainage Grid (Completed)", "MOHUA", "AMRUT-2", "MUNICIPAL_OPEN_DATA", 25.8120, 93.7820, "completed", 100.0, 49.0, 9, "2025-02-07"),
    ("JN-SK-2024-101", "SK", "Namchi", "Namchi Jorethang Smart Heritage Walkway & Drains (Completed)", "MOHUA", "SMART-CITY", "MUNICIPAL_OPEN_DATA", 27.1320, 88.2820, "completed", 100.0, 42.0, 9, "2025-03-22"),
    ("JN-TR-2024-101", "TR", "Gomati", "Udaipur Gomati Rural Sanitation & Market Road (Completed)", "DDWS", "SBM-G", "EGRAMSWARAJ", 23.5380, 91.4910, "completed", 100.0, 36.0, 9, "2025-01-21"),
    ("JN-LA-2024-101", "LA", "Kargil", "Kargil Drass Solar-Passive Community Health Block (Completed)", "MOHFW", "PM-ABHIM", "DATA_GOV_IN", 34.4310, 75.7620, "completed", 100.0, 44.0, 4, "2024-12-12"),
    ("JN-CH-2024-101", "CH", "Manimajra Zone", "Manimajra 24x7 Pressurized Water Pilot Grid (Completed)", "MOHUA", "AMRUT-2", "MUNICIPAL_OPEN_DATA", 30.7180, 76.8390, "completed", 100.0, 58.0, 4, "2025-03-17"),
    ("JN-PY-2024-101", "PY", "Karaikal", "Karaikal Thirunallar Rural Tap Water & Canal Works (Completed)", "DDWS", "JJM-IN", "DATA_GOV_IN", 10.9220, 79.7920, "completed", 100.0, 39.0, 6, "2025-02-27"),
    ("JN-AN-2024-101", "AN", "Nicobar", "Car Nicobar Solar Microgrid & Jetty Resilience Road (Completed)", "MORD", "PMGSY-III", "DATA_GOV_IN", 9.1620, 92.7920, "completed", 100.0, 46.0, 6, "2025-03-05"),
]
