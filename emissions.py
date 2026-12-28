"""Carbon footprint calculation for EcoTrack.

All factors are published averages, in kg CO2e. Results are approximate.
"UK 2026" below means the UK Government GHG Conversion Factors 2026 (DESNZ).
"""

DAYS_IN = {"Day": 1, "Week": 7, "Month": 30, "Year": 365}

# ---------------- ENERGY ----------------
# kg CO2 per kWh. India grid average for 2025-26, Central Electricity
# Authority, CO2 Baseline Database v22.0.
ELECTRICITY_KG_PER_KWH = 0.675

# kg CO2e per 14.2 kg cylinder: UK 2026, LPG, 2.93936 kg per kg burned.
LPG_KG_PER_CYLINDER = 14.2 * 2.93936

# kg CO2e per standard cubic metre of piped gas: UK 2026, natural gas.
PNG_KG_PER_SCM = 2.02633

# One hour of streaming uses 0.077 kWh: 72% in the screen you watch, the rest
# in networks and data centres (IEA, December 2020). Your own screen is on your
# electricity bill, so only the rest is added for internet use.
STREAMING_KWH_PER_HOUR = 0.077
SCREEN_KWH_PER_HOUR = STREAMING_KWH_PER_HOUR * 0.72
INTERNET_KWH_PER_HOUR = STREAMING_KWH_PER_HOUR * 0.28

# ---------------- TRAVEL ----------------
# kg CO2e per km, for each vehicle and what it runs on.
TRAVEL_KG_PER_KM = {
    # UK 2026, average car.
    ("Car", "Petrol"): 0.16152,
    ("Car", "Diesel"): 0.17265,
    ("Car", "CNG"): 0.17314,
    # UK 2026, 0.20358 kWh per km, charged from the Indian grid.
    ("Car", "Electric"): 0.20358 * ELECTRICITY_KG_PER_KWH,
    # Average new two-wheeler sold in India, ICCT, August 2021.
    ("Bike", "Petrol"): 0.0412,
    # Bajaj Freedom 125: 94.15 km per kg of CNG in Autocar India's city test.
    # CNG burned: UK 2026, natural gas, 2.50772 kg per kg.
    ("Bike", "CNG"): 2.50772 / 94.15,
    # ICCT, August 2021: 0.041 kWh per km for motorcycles, 0.037 for scooters.
    ("Bike", "Electric"): 0.039 * ELECTRICITY_KG_PER_KWH,
    # City bus, per passenger. India GHG Program, "India Specific Road
    # Transport Emission Factors", 2015.
    ("Public Transport", None): 0.015161,
    ("Walking", None): 0.0,
}

# Fuels that can be chosen for each vehicle. Diesel motorbikes and scooters
# are not listed because none are on general sale in India.
FUELS = {"Car": ["Petrol", "Diesel", "CNG"], "Bike": ["Petrol", "CNG"]}

# kg CO2e per one-way flight: an assumed distance x UK 2026, average passenger,
# including the extra warming effect of flying (short-haul, international).
FLIGHT_KM = {"india": 1150, "abroad": 5000}
FLIGHT_KG = {
    "india": FLIGHT_KM["india"] * 0.12786,
    "abroad": FLIGHT_KM["abroad"] * 0.14253,
}

# ---------------- FOOD ----------------
# kg CO2e per day for a 2,000 kcal diet. Scarborough et al. (2014), Climatic
# Change 125, 179-192: medium meat-eaters, vegetarians and vegans in the UK.
DIET_KG_PER_2000_KCAL = {
    "Non-Vegetarian": 5.63,
    "Vegetarian": 3.81,
    "Vegan": 2.89,
}

# kcal needed per day per kg of body weight. ICMR-NIN 2020, requirements for a
# 65 kg man and a 55 kg woman.
KCAL_PER_KG = {
    "Male": {"Light": 2110 / 65, "Moderate": 2710 / 65, "Heavy": 3470 / 65},
    "Female": {"Light": 1660 / 55, "Moderate": 2130 / 55, "Heavy": 2720 / 55},
}

# ---------------- WASTE ----------------
# kg CO2e per kg of mixed household waste sent to landfill: UK 2026.
WASTE_KG_PER_KG = 0.49729

# Weight of a full bag in kg. The app shows these so people can pick by weight.
BAG_KG = {"Small": 2, "Medium": 4, "Large": 7, "Extra large": 10}

# How much lower the footprint of making each material is when it is recycled
# instead of new: UK 2026, material use, closed-loop against primary.
RECYCLED_SAVING = {
    "Metal": 1 - 1523.5 / 5112.3,
    "Plastic": 1 - 1573.1 / 3170.5,
    "Glass": 1 - 823.2 / 1402.8,
    "Paper": 1 - 1067.3 / 1287.0,
}

# ---------------- CONSUMPTION ----------------
# UK 2026, new clothing: 22.31 kg per kg. One garment is counted as 300 g.
GARMENT_KG = 0.3
CLOTHES_KG_EACH = GARMENT_KG * 22.31

# kg CO2e per litre to supply water and treat it afterwards: UK 2026.
WATER_KG_PER_LITRE = (0.1913 + 0.17088) / 1000
SHOWER_LITRES_PER_MINUTE = 10  # one-star shower, MoHUA plumbing guidelines
BUCKET_LITRES = 20
BATHS_PER_DAY = {"Less than daily": 4 / 7, "Daily": 1, "Twice a day": 2}

# kWh to heat one litre of water by 20 degrees C.
HEAT_KWH_PER_LITRE = 4.186 * 20 / 3600

# ---------------- RESULT ----------------
# kg CO2 absorbed by one city tree over its first 10 years. US EPA, Greenhouse
# Gas Equivalencies Calculator.
KG_PER_TREE_10_YEARS = 60


def per_day(amount, period):
    """Convert an amount given for a day, week or month to a daily amount."""
    return amount / DAYS_IN[period]


def fuel_of(answers):
    """Return what the user's vehicle runs on, or None if it has no engine."""
    if answers["transport"] not in FUELS:
        return None
    return "Electric" if answers["power"] == "Electric" else answers["fuel"]


def travel_km_per_day(answers):
    if answers["transport"] == "Walking":
        return 0.0
    return per_day(answers["distance"], answers["distance_period"])


def electricity_per_day(answers):
    """Return one person's share of the home's electricity, in kWh a day."""
    return per_day(answers["electricity"], answers["electricity_period"]) / answers["people"]


def bath_litres_per_day(answers):
    litres = BUCKET_LITRES
    if answers["bath_type"] == "Shower":
        litres = SHOWER_LITRES_PER_MINUTE * answers["shower_minutes"]
    return litres * BATHS_PER_DAY[answers["bath_often"]]


def kcal_per_day(answers):
    """Return the energy a person needs, from sex, weight and activity."""
    activity = answers["activity"]
    if answers["gender"] in KCAL_PER_KG:
        rate = KCAL_PER_KG[answers["gender"]][activity]
    else:
        rate = sum(table[activity] for table in KCAL_PER_KG.values()) / len(KCAL_PER_KG)
    return rate * answers["weight"]


def travel(answers):
    road = TRAVEL_KG_PER_KM[answers["transport"], fuel_of(answers)] * travel_km_per_day(answers)
    flights = sum(answers[f"flights_{place}"] * kg for place, kg in FLIGHT_KG.items())
    return road + flights / DAYS_IN["Year"]


def energy(answers):
    kg = electricity_per_day(answers) * ELECTRICITY_KG_PER_KWH
    if "LPG cylinder" in answers["cooking"]:
        kg += LPG_KG_PER_CYLINDER / answers["cylinder_days"] / answers["people"]
    if "Piped gas (PNG)" in answers["cooking"]:
        kg += per_day(answers["png_scm"], "Month") * PNG_KG_PER_SCM / answers["people"]
    return kg + answers["internet_hours"] * INTERNET_KWH_PER_HOUR * ELECTRICITY_KG_PER_KWH


def food(answers):
    return DIET_KG_PER_2000_KCAL[answers["diet"]] * kcal_per_day(answers) / 2000


def waste(answers):
    kg_thrown = answers["bags"] * BAG_KG[answers["bag_size"]]
    return per_day(kg_thrown, "Week") * WASTE_KG_PER_KG / answers["people"]


def consumption(answers):
    clothes = per_day(answers["clothes"], "Month") * CLOTHES_KG_EACH
    return clothes + bath_litres_per_day(answers) * WATER_KG_PER_LITRE


def calculate_carbon_footprint(answers):
    """Return one person's kg CO2e per day for each part of their life."""
    return {
        "Travel": travel(answers),
        "Energy": energy(answers),
        "Food": food(answers),
        "Waste": waste(answers),
        "Consumption": consumption(answers),
    }


def impact_band(daily_total):
    """Place a daily total in one of EcoTrack's three bands."""
    if round(daily_total, 1) < 5:
        return "Low"
    if round(daily_total, 1) < 10:
        return "Moderate"
    return "High"
