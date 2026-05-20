"""
CivicResolve AI — India Locations Database
Comprehensive location list with auto-jurisdiction mapping.
"""

# Location → Jurisdiction mapping
# Each location maps to the most specific jurisdiction available
INDIA_LOCATIONS = {
    # ── Andhra Pradesh ──
    "Visakhapatnam, Andhra Pradesh": "Corporation-Visakhapatnam",
    "Vijayawada, Andhra Pradesh": "State-AndhraPradesh",
    "Guntur, Andhra Pradesh": "State-AndhraPradesh",
    "Nellore, Andhra Pradesh": "State-AndhraPradesh",
    "Kurnool, Andhra Pradesh": "State-AndhraPradesh",
    "Tirupati, Andhra Pradesh": "State-AndhraPradesh",
    "Rajahmundry, Andhra Pradesh": "State-AndhraPradesh",
    "Kakinada, Andhra Pradesh": "State-AndhraPradesh",
    "Anantapur, Andhra Pradesh": "State-AndhraPradesh",
    "Eluru, Andhra Pradesh": "State-AndhraPradesh",

    # ── Arunachal Pradesh ──
    "Itanagar, Arunachal Pradesh": "District-Itanagar",
    "Naharlagun, Arunachal Pradesh": "State-ArunachalPradesh",
    "Tawang, Arunachal Pradesh": "State-ArunachalPradesh",

    # ── Assam ──
    "Guwahati, Assam": "District-Guwahati",
    "Silchar, Assam": "State-Assam",
    "Dibrugarh, Assam": "State-Assam",
    "Jorhat, Assam": "State-Assam",
    "Nagaon, Assam": "State-Assam",
    "Tezpur, Assam": "State-Assam",
    "Tinsukia, Assam": "State-Assam",

    # ── Bihar ──
    "Patna, Bihar": "District-Patna",
    "Gaya, Bihar": "State-Bihar",
    "Bhagalpur, Bihar": "State-Bihar",
    "Muzaffarpur, Bihar": "State-Bihar",
    "Purnia, Bihar": "State-Bihar",
    "Darbhanga, Bihar": "State-Bihar",
    "Bihar Sharif, Bihar": "State-Bihar",
    "Arrah, Bihar": "State-Bihar",

    # ── Chhattisgarh ──
    "Raipur, Chhattisgarh": "District-Raipur",
    "Bhilai, Chhattisgarh": "State-Chhattisgarh",
    "Bilaspur, Chhattisgarh": "State-Chhattisgarh",
    "Korba, Chhattisgarh": "State-Chhattisgarh",
    "Durg, Chhattisgarh": "State-Chhattisgarh",
    "Rajnandgaon, Chhattisgarh": "State-Chhattisgarh",

    # ── Goa ──
    "Panaji, Goa": "District-Panaji",
    "Margao, Goa": "State-Goa",
    "Vasco da Gama, Goa": "State-Goa",
    "Mapusa, Goa": "State-Goa",
    "Ponda, Goa": "State-Goa",

    # ── Gujarat ──
    "Ahmedabad, Gujarat": "District-Ahmedabad",
    "Surat, Gujarat": "Corporation-Surat",
    "Vadodara, Gujarat": "State-Gujarat",
    "Rajkot, Gujarat": "State-Gujarat",
    "Bhavnagar, Gujarat": "State-Gujarat",
    "Jamnagar, Gujarat": "State-Gujarat",
    "Junagadh, Gujarat": "State-Gujarat",
    "Gandhinagar, Gujarat": "State-Gujarat",
    "Anand, Gujarat": "State-Gujarat",
    "Nadiad, Gujarat": "State-Gujarat",

    # ── Haryana ──
    "Faridabad, Haryana": "State-Haryana",
    "Gurgaon, Haryana": "State-Haryana",
    "Panipat, Haryana": "State-Haryana",
    "Ambala, Haryana": "State-Haryana",
    "Yamunanagar, Haryana": "State-Haryana",
    "Rohtak, Haryana": "State-Haryana",
    "Hisar, Haryana": "State-Haryana",
    "Karnal, Haryana": "State-Haryana",
    "Sonipat, Haryana": "State-Haryana",

    # ── Himachal Pradesh ──
    "Shimla, Himachal Pradesh": "District-Shimla",
    "Dharamshala, Himachal Pradesh": "State-HimachalPradesh",
    "Solan, Himachal Pradesh": "State-HimachalPradesh",
    "Mandi, Himachal Pradesh": "State-HimachalPradesh",
    "Kullu, Himachal Pradesh": "State-HimachalPradesh",
    "Manali, Himachal Pradesh": "State-HimachalPradesh",

    # ── Jharkhand ──
    "Ranchi, Jharkhand": "District-Ranchi",
    "Jamshedpur, Jharkhand": "State-Jharkhand",
    "Dhanbad, Jharkhand": "State-Jharkhand",
    "Bokaro Steel City, Jharkhand": "State-Jharkhand",
    "Deoghar, Jharkhand": "State-Jharkhand",
    "Hazaribagh, Jharkhand": "State-Jharkhand",

    # ── Karnataka ──
    "Bengaluru, Karnataka": "District-Bengaluru",
    "Mysuru, Karnataka": "State-Karnataka",
    "Hubballi, Karnataka": "State-Karnataka",
    "Mangaluru, Karnataka": "State-Karnataka",
    "Belagavi, Karnataka": "State-Karnataka",
    "Davanagere, Karnataka": "State-Karnataka",
    "Ballari, Karnataka": "State-Karnataka",
    "Tumakuru, Karnataka": "State-Karnataka",
    "Shivamogga, Karnataka": "State-Karnataka",
    "Raichur, Karnataka": "State-Karnataka",
    "Hassan, Karnataka": "State-Karnataka",

    # ── Kerala (comprehensive) ──
    "Thiruvananthapuram, Kerala": "District-Thiruvananthapuram",
    "Kochi, Kerala": "Corporation-Kochi",
    "Kozhikode, Kerala": "District-Kozhikode",
    "Thrissur, Kerala": "District-Thrissur",
    "Kollam, Kerala": "District-Kollam",
    "Palakkad, Kerala": "District-Palakkad",
    "Alappuzha, Kerala": "District-Alappuzha",
    "Kannur, Kerala": "District-Kannur",
    "Kottayam, Kerala": "District-Kottayam",
    "Malappuram, Kerala": "District-Malappuram",
    "Wayanad, Kerala": "District-Wayanad",
    "Idukki, Kerala": "District-Idukki",
    "Kasaragod, Kerala": "District-Kasaragod",
    "Pathanamthitta, Kerala": "District-Pathanamthitta",
    "Thalassery, Kerala": "Municipality-Thalassery",
    "Perinthalmanna, Kerala": "Municipality-Malappuram",
    "Mattancherry, Kerala": "Corporation-Kochi",
    "Guruvayur, Kerala": "District-Thrissur",
    "Chalakudy, Kerala": "District-Thrissur",
    "Munnar, Kerala": "District-Idukki",
    "Thekkady, Kerala": "District-Idukki",
    "Kumarakom, Kerala": "District-Kottayam",
    "Varkala, Kerala": "District-Thiruvananthapuram",
    "Kovalam, Kerala": "District-Thiruvananthapuram",
    "Fort Kochi, Kerala": "Corporation-Kochi",

    # ── Madhya Pradesh ──
    "Bhopal, Madhya Pradesh": "District-Bhopal",
    "Indore, Madhya Pradesh": "Corporation-Indore",
    "Jabalpur, Madhya Pradesh": "State-MadhyaPradesh",
    "Gwalior, Madhya Pradesh": "State-MadhyaPradesh",
    "Ujjain, Madhya Pradesh": "State-MadhyaPradesh",
    "Sagar, Madhya Pradesh": "State-MadhyaPradesh",
    "Dewas, Madhya Pradesh": "State-MadhyaPradesh",
    "Satna, Madhya Pradesh": "State-MadhyaPradesh",
    "Ratlam, Madhya Pradesh": "State-MadhyaPradesh",

    # ── Maharashtra ──
    "Mumbai, Maharashtra": "District-Mumbai",
    "Pune, Maharashtra": "District-Pune",
    "Nagpur, Maharashtra": "Corporation-Nagpur",
    "Thane, Maharashtra": "State-Maharashtra",
    "Nashik, Maharashtra": "State-Maharashtra",
    "Aurangabad, Maharashtra": "State-Maharashtra",
    "Solapur, Maharashtra": "State-Maharashtra",
    "Kolhapur, Maharashtra": "State-Maharashtra",
    "Navi Mumbai, Maharashtra": "State-Maharashtra",
    "Amravati, Maharashtra": "State-Maharashtra",
    "Sangli, Maharashtra": "State-Maharashtra",
    "Akola, Maharashtra": "State-Maharashtra",
    "Latur, Maharashtra": "State-Maharashtra",

    # ── Manipur ──
    "Imphal, Manipur": "District-Imphal",
    "Thoubal, Manipur": "State-Manipur",
    "Bishnupur, Manipur": "State-Manipur",

    # ── Meghalaya ──
    "Shillong, Meghalaya": "District-Shillong",
    "Tura, Meghalaya": "State-Meghalaya",
    "Jowai, Meghalaya": "State-Meghalaya",

    # ── Mizoram ──
    "Aizawl, Mizoram": "District-Aizawl",
    "Lunglei, Mizoram": "State-Mizoram",

    # ── Nagaland ──
    "Kohima, Nagaland": "District-Kohima",
    "Dimapur, Nagaland": "State-Nagaland",

    # ── Odisha ──
    "Bhubaneswar, Odisha": "District-Bhubaneswar",
    "Cuttack, Odisha": "State-Odisha",
    "Rourkela, Odisha": "State-Odisha",
    "Berhampur, Odisha": "State-Odisha",
    "Sambalpur, Odisha": "State-Odisha",
    "Puri, Odisha": "State-Odisha",
    "Balasore, Odisha": "State-Odisha",

    # ── Punjab ──
    "Ludhiana, Punjab": "State-Punjab",
    "Amritsar, Punjab": "State-Punjab",
    "Jalandhar, Punjab": "State-Punjab",
    "Patiala, Punjab": "State-Punjab",
    "Bathinda, Punjab": "State-Punjab",
    "Mohali, Punjab": "State-Punjab",
    "Pathankot, Punjab": "State-Punjab",
    "Hoshiarpur, Punjab": "State-Punjab",

    # ── Rajasthan ──
    "Jaipur, Rajasthan": "District-Jaipur",
    "Jodhpur, Rajasthan": "State-Rajasthan",
    "Udaipur, Rajasthan": "State-Rajasthan",
    "Kota, Rajasthan": "State-Rajasthan",
    "Bikaner, Rajasthan": "State-Rajasthan",
    "Ajmer, Rajasthan": "State-Rajasthan",
    "Bhilwara, Rajasthan": "State-Rajasthan",
    "Alwar, Rajasthan": "State-Rajasthan",
    "Sikar, Rajasthan": "State-Rajasthan",

    # ── Sikkim ──
    "Gangtok, Sikkim": "District-Gangtok",
    "Namchi, Sikkim": "State-Sikkim",

    # ── Tamil Nadu ──
    "Chennai, Tamil Nadu": "District-Chennai",
    "Coimbatore, Tamil Nadu": "Corporation-Coimbatore",
    "Madurai, Tamil Nadu": "State-TamilNadu",
    "Tiruchirappalli, Tamil Nadu": "State-TamilNadu",
    "Salem, Tamil Nadu": "State-TamilNadu",
    "Tirunelveli, Tamil Nadu": "State-TamilNadu",
    "Erode, Tamil Nadu": "State-TamilNadu",
    "Vellore, Tamil Nadu": "State-TamilNadu",
    "Thoothukudi, Tamil Nadu": "State-TamilNadu",
    "Thanjavur, Tamil Nadu": "State-TamilNadu",
    "Dindigul, Tamil Nadu": "State-TamilNadu",
    "Tiruppur, Tamil Nadu": "State-TamilNadu",
    "Kanchipuram, Tamil Nadu": "State-TamilNadu",
    "Ooty, Tamil Nadu": "State-TamilNadu",
    "Nagercoil, Tamil Nadu": "State-TamilNadu",

    # ── Telangana ──
    "Hyderabad, Telangana": "District-Hyderabad",
    "Warangal, Telangana": "State-Telangana",
    "Nizamabad, Telangana": "State-Telangana",
    "Karimnagar, Telangana": "State-Telangana",
    "Khammam, Telangana": "State-Telangana",
    "Secunderabad, Telangana": "District-Hyderabad",
    "Ramagundam, Telangana": "State-Telangana",

    # ── Tripura ──
    "Agartala, Tripura": "District-Agartala",
    "Udaipur, Tripura": "State-Tripura",

    # ── Uttar Pradesh ──
    "Lucknow, Uttar Pradesh": "District-Lucknow",
    "Kanpur, Uttar Pradesh": "State-UttarPradesh",
    "Agra, Uttar Pradesh": "State-UttarPradesh",
    "Varanasi, Uttar Pradesh": "State-UttarPradesh",
    "Allahabad, Uttar Pradesh": "State-UttarPradesh",
    "Meerut, Uttar Pradesh": "State-UttarPradesh",
    "Ghaziabad, Uttar Pradesh": "State-UttarPradesh",
    "Noida, Uttar Pradesh": "State-UttarPradesh",
    "Bareilly, Uttar Pradesh": "State-UttarPradesh",
    "Aligarh, Uttar Pradesh": "State-UttarPradesh",
    "Moradabad, Uttar Pradesh": "State-UttarPradesh",
    "Gorakhpur, Uttar Pradesh": "State-UttarPradesh",
    "Firozabad, Uttar Pradesh": "State-UttarPradesh",
    "Jhansi, Uttar Pradesh": "State-UttarPradesh",
    "Mathura, Uttar Pradesh": "State-UttarPradesh",
    "Ayodhya, Uttar Pradesh": "State-UttarPradesh",

    # ── Uttarakhand ──
    "Dehradun, Uttarakhand": "District-Dehradun",
    "Haridwar, Uttarakhand": "State-Uttarakhand",
    "Rishikesh, Uttarakhand": "State-Uttarakhand",
    "Haldwani, Uttarakhand": "State-Uttarakhand",
    "Roorkee, Uttarakhand": "State-Uttarakhand",
    "Nainital, Uttarakhand": "State-Uttarakhand",
    "Mussoorie, Uttarakhand": "State-Uttarakhand",

    # ── West Bengal ──
    "Kolkata, West Bengal": "District-Kolkata",
    "Howrah, West Bengal": "State-WestBengal",
    "Asansol, West Bengal": "State-WestBengal",
    "Durgapur, West Bengal": "State-WestBengal",
    "Siliguri, West Bengal": "State-WestBengal",
    "Bardhaman, West Bengal": "State-WestBengal",
    "Malda, West Bengal": "State-WestBengal",
    "Kharagpur, West Bengal": "State-WestBengal",
    "Darjeeling, West Bengal": "State-WestBengal",

    # ── Union Territories ──
    "Port Blair, Andaman & Nicobar": "UT-AndamanNicobar",
    "Chandigarh": "UT-Chandigarh",
    "Silvassa, Dadra & Nagar Haveli": "UT-DadraHaveli",
    "New Delhi": "UT-Delhi",
    "South Delhi": "UT-Delhi",
    "North Delhi": "UT-Delhi",
    "East Delhi": "UT-Delhi",
    "West Delhi": "UT-Delhi",
    "Central Delhi": "UT-Delhi",
    "Dwarka, Delhi": "UT-Delhi",
    "Rohini, Delhi": "UT-Delhi",
    "Srinagar, J&K": "UT-JammuKashmir",
    "Jammu, J&K": "UT-JammuKashmir",
    "Anantnag, J&K": "UT-JammuKashmir",
    "Baramulla, J&K": "UT-JammuKashmir",
    "Leh, Ladakh": "UT-Ladakh",
    "Kargil, Ladakh": "UT-Ladakh",
    "Kavaratti, Lakshadweep": "UT-Lakshadweep",
    "Puducherry": "UT-Puducherry",
    "Karaikal, Puducherry": "UT-Puducherry",
}


def get_all_locations() -> list:
    """Return sorted list of all locations."""
    return sorted(INDIA_LOCATIONS.keys())


def get_jurisdiction_for_location(location: str) -> str:
    """Return jurisdiction for a given location, or empty string."""
    return INDIA_LOCATIONS.get(location, "")
