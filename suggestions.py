"""Personal suggestions, worked out from the user's answers with fixed rules."""

from emissions import (
    BATHS_PER_DAY,
    CLOTHES_KG_EACH,
    DAYS_IN,
    DIET_KG_PER_2000_KCAL,
    ELECTRICITY_KG_PER_KWH,
    FLIGHT_KG,
    HEAT_KWH_PER_LITRE,
    RECYCLED_SAVING,
    SCREEN_KWH_PER_HOUR,
    SHOWER_LITRES_PER_MINUTE,
    TRAVEL_KG_PER_KM,
    electricity_per_day,
    food,
    fuel_of,
    travel_km_per_day,
)

MOST_WITH_SAVING = 5
MOST_WITHOUT_SAVING = 2


def build_suggestions(answers):
    """Return (icon, text, kg CO2e saved per day) tuples, largest saving first.

    Tips whose saving can't be worked out from the answers have a saving of 0.
    """
    tips = (
        travel_tips(answers)
        + energy_tips(answers)
        + food_tips(answers)
        + waste_tips(answers)
        + consumption_tips(answers)
    )
    saving = sorted((tip for tip in tips if tip[2] > 0), key=lambda tip: tip[2], reverse=True)
    others = [tip for tip in tips if tip[2] <= 0]
    return saving[:MOST_WITH_SAVING] + others[:MOST_WITHOUT_SAVING]


def travel_tips(answers):
    tips = []
    transport, fuel, km = answers["transport"], fuel_of(answers), travel_km_per_day(answers)
    if transport in ("Car", "Bike"):
        vehicle = "car" if transport == "Car" else "bike or scooter"
        rate = TRAVEL_KG_PER_KM[transport, fuel]
        bus = TRAVEL_KG_PER_KM["Public Transport", None]
        tips.append((
            "directions_bus",
            f"You travel about {km:,.0f} km a day by {vehicle}. Take the bus on two days a week.",
            (rate - bus) * km * 2 / 7,
        ))
        if fuel != "Electric":
            tips.append((
                "ev_station",
                f"When you replace your {vehicle}, consider an electric one.",
                (rate - TRAVEL_KG_PER_KM[transport, "Electric"]) * km,
            ))
    elif transport == "Public Transport":
        tips.append((
            "directions_bus",
            "You already take the bus, which adds far less per kilometre than a car. Keep it up.",
            0,
        ))
    else:
        tips.append((
            "directions_walk",
            "Walking and cycling add nothing to your footprint. Keep it up.",
            0,
        ))
    if answers["flights_india"]:
        tips.append((
            "train",
            "Take the train instead of one flight within India this year. The "
            "saving shown leaves out the train's own emissions.",
            FLIGHT_KG["india"] / DAYS_IN["Year"],
        ))
    return tips


def energy_tips(answers):
    tips = []
    if electricity_per_day(answers) >= 1:
        tips.append((
            "bolt",
            f"Your share of the bill is about {electricity_per_day(answers):.1f} units a day. "
            "Use one unit less, starting with the AC, geyser and lights left on.",
            ELECTRICITY_KG_PER_KWH,
        ))
    if answers["water_heating"] == "Electric geyser" and answers["bath_type"] == "Shower":
        extra = answers["shower_minutes"] - 5
        if extra > 0:
            litres = extra * SHOWER_LITRES_PER_MINUTE * BATHS_PER_DAY[answers["bath_often"]]
            tips.append((
                "shower",
                f"Cut hot showers from {answers['shower_minutes']} minutes to 5.",
                litres * HEAT_KWH_PER_LITRE * ELECTRICITY_KG_PER_KWH,
            ))
    if answers["screen_hours"] >= 4:
        tips.append((
            "tv",
            f"You spend {answers['screen_hours']} hours a day at a screen. Switch it off "
            "for two of them.",
            2 * SCREEN_KWH_PER_HOUR * ELECTRICITY_KG_PER_KWH,
        ))
    if answers["efficient"] != "Yes":
        tips.append((
            "energy_savings_leaf",
            "When you buy an AC, fridge or fan, choose one with a 5-star BEE label.",
            0,
        ))
    return tips


def food_tips(answers):
    diet, meat = answers["diet"], DIET_KG_PER_2000_KCAL["Non-Vegetarian"]
    if diet == "Non-Vegetarian":
        lower = 1 - DIET_KG_PER_2000_KCAL["Vegetarian"] / meat
        return [("restaurant", "Eat vegetarian on two days a week.", food(answers) * lower * 2 / 7)]
    lower = 1 - DIET_KG_PER_2000_KCAL[diet] / meat
    return [(
        "restaurant",
        f"Your {diet.lower()} diet adds about {lower:.0%} less than a diet with meat. Nicely done.",
        0,
    )]


def waste_tips(answers):
    missing = [name for name in RECYCLED_SAVING if name not in answers["recycles"]]
    if not missing:
        return [("recycling", "You recycle all four materials. Keep it up.", 0)]
    best = missing[0]
    return [(
        "recycling",
        f"Start recycling {best.lower()}. Making it from recycled material adds about "
        f"{RECYCLED_SAVING[best]:.0%} less than making it new.",
        0,
    )]


def consumption_tips(answers):
    if answers["clothes"] < 1:
        return []
    return [(
        "checkroom",
        "Buy one fewer new garment a month, or buy it second-hand.",
        CLOTHES_KG_EACH / DAYS_IN["Month"],
    )]
