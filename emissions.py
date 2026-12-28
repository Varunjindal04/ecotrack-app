"""Daily carbon footprint estimate for EcoTrack.

All factors are published averages, in kg CO2e. Results are approximate.
"""

# kg CO2e per km travelled.
# UK Government GHG Conversion Factors 2026 (DESNZ): average car, average
# motorbike and average local bus (per passenger). These are UK averages, used
# because they cover every option in one source.
TRANSPORT_KG_PER_KM = {
    "Car": 0.166,
    "Bike": 0.114,
    "Public Transport": 0.102,
    "Walking": 0.0,
}

# kg CO2 per kWh.
# India grid average for 2025-26, Central Electricity Authority,
# CO2 Baseline Database v22.0.
ELECTRICITY_KG_PER_KWH = 0.675

# kg CO2e per day.
# Scarborough et al. (2014), Climatic Change 125, 179-192: medium
# meat-eaters, vegetarians and vegans in the UK.
DIET_KG_PER_DAY = {
    "Non-Vegetarian": 5.63,
    "Vegetarian": 3.81,
    "Vegan": 2.89,
}


def calculate_carbon_footprint(transport, distance, electricity, diet):
    """Return the estimated footprint in kg CO2e per day, to 2 decimals."""
    total = (
        TRANSPORT_KG_PER_KM[transport] * distance
        + ELECTRICITY_KG_PER_KWH * electricity
        + DIET_KG_PER_DAY[diet]
    )
    return round(total, 2)
