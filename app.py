"""EcoTrack: estimate a personal carbon footprint from everyday habits."""

from pathlib import Path

import streamlit as st

from emissions import (
    BAG_KG,
    BATHS_PER_DAY,
    DAYS_IN,
    DIET_KG_PER_2000_KCAL,
    FUELS,
    RECYCLED_SAVING,
    TRAVEL_KG_PER_KM,
    calculate_carbon_footprint,
    impact_band,
    per_day,
)
from results import METHOD, show_band, show_pie, show_suggestions, show_trees
from scene import as_data_uri, landscape
from suggestions import build_suggestions

st.set_page_config(page_title="EcoTrack", page_icon="🌱", layout="wide")

DIET_NOTES = {
    "Vegetarian": "Dairy or eggs, no meat or fish",
    "Non-Vegetarian": "Meat or fish on a usual day",
    "Vegan": "Nothing from animals",
}
ACTIVITY_NOTES = {
    "Light": "Mostly sitting: study, office or driving",
    "Moderate": "On your feet for much of the day",
    "Heavy": "Physical work or hard training most days",
}
TRANSPORT_NOTES = {
    "Car": "Your own car, or a taxi",
    "Bike": "Motorbike or scooter",
    "Public Transport": "Bus",
    "Walking": "On foot or by bicycle",
}
BLANK = {
    # Personal
    "gender": None, "weight": 60.0, "activity": None, "diet": None, "people": 4,
    # Travel
    "transport": None, "power": None, "fuel": None,
    "distance_period": "Day", "distance": 0.0, "flights_india": 0, "flights_abroad": 0,
    # Waste
    "bag_size": "Small", "bags": 3, "recycles": [],
    # Energy
    "electricity_period": "Month", "electricity": 0.0, "cooking": [], "cylinder_days": 45,
    "png_scm": 12.0, "water_heating": None, "efficient": None, "screen_hours": 3,
    "internet_hours": 3,
    # Consumption
    "bath_often": "Daily", "bath_type": None, "shower_minutes": 8, "clothes": 1,
    # Result
    "result_period": "Month",
}

# Answers live here because Streamlit forgets a widget when you leave its page.
answers = st.session_state.setdefault("answers", dict(BLANK))


def ask(widget, name, *args, **kwargs):
    """Show an input that remembers its answer from page to page."""
    key = f"input_{name}"
    if key not in st.session_state:
        st.session_state[key] = answers[name]
    answers[name] = widget(*args, key=key, **kwargs)
    return answers[name]


def set_background(**scene):
    image = as_data_uri(landscape(**scene))
    st.html(f"<style>.stApp{{background-image:url('{image}')}}</style>")


def did_you_know(fact):
    with st.expander("Did you know?", icon=":material/lightbulb:"):
        st.write(fact)


def next_button(label, page, back, problem=None):
    left, right = st.columns([1, 2])
    if left.button("Back", width="stretch"):
        st.switch_page(back)
    if right.button(label, type="primary", width="stretch"):
        if problem:
            st.error(problem)
        else:
            st.switch_page(page)


# ---------------- WHAT IS STILL MISSING ----------------
def missing_personal():
    if answers["gender"] is None:
        return "Choose your gender."
    if answers["activity"] is None:
        return "Choose how active your day is."
    if answers["diet"] is None:
        return "Choose your diet."
    return None


def missing_travel():
    transport = answers["transport"]
    if transport is None:
        return "Choose how you travel."
    if transport in FUELS:
        if answers["power"] is None:
            return "Choose fuel or electric."
        if answers["power"] == "Fuel" and answers["fuel"] not in FUELS[transport]:
            return "Choose the type of fuel."
    if transport != "Walking" and answers["distance"] <= 0:
        return "Enter how many kilometres you travel."
    return None


def missing_energy():
    if answers["electricity"] <= 0:
        return "Enter the units on your electricity bill."
    if not answers["cooking"]:
        return "Choose what you cook on."
    if answers["water_heating"] is None:
        return "Choose how you heat water."
    if answers["efficient"] is None:
        return "Tell us if you look for energy-saving devices."
    return None


def missing_consumption():
    return "Choose shower or bucket." if answers["bath_type"] is None else None


# ---------------- PAGES ----------------
def home():
    set_background(time="dawn", vehicle="Public Transport")
    with st.container(key="panel"):
        st.title("How big is your carbon footprint?", anchor=False)
        st.write(
            "Answer five short pages about your diet, travel, waste, energy and "
            "shopping. EcoTrack estimates your monthly emission, shows where it "
            "comes from and suggests how to bring it down."
        )
        st.caption("It takes about three minutes. Keep your electricity bill handy.")
        if st.button("Calculate your carbon footprint", type="primary", width="stretch"):
            st.switch_page(PERSONAL)


def personal():
    set_background(time="dawn")
    with st.container(key="panel"):
        st.title("About you", anchor=False)
        ask(st.radio, "gender", "Gender", ["Female", "Male", "Other"], horizontal=True)
        ask(
            st.number_input, "weight", "Weight (kg)",
            min_value=25.0, max_value=250.0, step=1.0, format="%.0f",
        )
        ask(
            st.radio, "activity", "How active is your usual day?",
            list(ACTIVITY_NOTES), captions=list(ACTIVITY_NOTES.values()),
        )
        st.caption("Gender, weight and activity are used only to estimate how much food you need.")
        ask(
            st.radio, "diet", "Diet",
            list(DIET_NOTES), captions=list(DIET_NOTES.values()),
        )
        ask(
            st.slider, "people", "How many people live in your home, including you?",
            min_value=1, max_value=12,
        )
        lower = 1 - DIET_KG_PER_2000_KCAL["Vegetarian"] / DIET_KG_PER_2000_KCAL["Non-Vegetarian"]
        did_you_know(
            f"For the same amount of food energy, a vegetarian diet adds about {lower:.0%} "
            "less than a diet with meat, according to a UK study of 55,000 people."
        )
        next_button("Next: travel", TRAVEL, back=HOME, problem=missing_personal())


def travel():
    # Read the choice before drawing, so the vehicle on the road matches it.
    chosen = st.session_state.get("input_transport", answers["transport"])
    set_background(time="dawn", vehicle=chosen)
    with st.container(key="panel"):
        st.title("Travel", anchor=False)
        transport = ask(
            st.radio, "transport", "What do you travel by most?",
            list(TRANSPORT_NOTES), captions=list(TRANSPORT_NOTES.values()),
        )
        if transport in FUELS:
            ask_fuel(transport)
        if transport == "Walking":
            st.write("Walking and cycling add no emissions, so there is no distance to enter.")
        elif transport:
            ask_distance(transport)
        st.markdown("**Flights in the last 12 months**")
        st.caption("Count each direction as one flight. Delhi to Mumbai and back is 2.")
        india, abroad = st.columns(2)
        with india:
            ask(st.number_input, "flights_india", "Within India", min_value=0, step=1)
        with abroad:
            ask(st.number_input, "flights_abroad", "To or from abroad", min_value=0, step=1)
        times = TRAVEL_KG_PER_KM["Car", "Petrol"] / TRAVEL_KG_PER_KM["Public Transport", None]
        did_you_know(
            f"One kilometre in a petrol car adds about {times:.0f} times as much as one "
            "kilometre on a city bus, for each passenger."
        )
        next_button("Next: waste", WASTE, back=PERSONAL, problem=missing_travel())


def ask_fuel(transport):
    vehicle = "car" if transport == "Car" else "bike or scooter"
    power = ask(
        st.radio, "power", f"What does your {vehicle} run on?",
        ["Fuel", "Electric"], horizontal=True,
    )
    if power == "Fuel":
        # After a change from car to bike, the old fuel may no longer be offered.
        if st.session_state.get("input_fuel", answers["fuel"]) not in FUELS[transport]:
            st.session_state["input_fuel"] = None
        ask(st.radio, "fuel", "Which fuel?", FUELS[transport], horizontal=True)


def ask_distance(transport):
    period = ask(
        st.radio, "distance_period", "I know my distance for one",
        ["Day", "Week", "Month"], horizontal=True,
    )
    ride = {"Car": "by car", "Bike": "by bike or scooter"}.get(transport, "by bus")
    distance = ask(
        st.number_input, "distance",
        f"Total kilometres you travel {ride} in one {period.lower()}",
        min_value=0.0, step=1.0, format="%.1f",
    )
    if distance:
        daily = per_day(distance, period)
        st.info(f"That is about {daily:,.1f} km a day, or {daily * DAYS_IN['Month']:,.0f} km a month.")
    else:
        st.caption(
            "Count going and coming back. If your office is 10 km away, that is "
            "20 km for one day, or 120 km for a 6-day week."
        )


def waste():
    set_background(time="noon")
    with st.container(key="panel"):
        st.title("Waste", anchor=False)
        ask(
            st.radio, "bag_size", "How big is your home's rubbish bag?",
            list(BAG_KG), captions=[f"About {kg} kg when full" for kg in BAG_KG.values()],
        )
        ask(
            st.slider, "bags", "How many bags does your home throw out in one week?",
            min_value=0, max_value=21,
        )
        ask(
            st.multiselect, "recycles", "Which of these do you recycle or give to a kabadiwala?",
            ["Paper", "Plastic", "Metal", "Glass"], placeholder="Choose any that apply",
        )
        did_you_know(
            f"Cans made from recycled metal add about {RECYCLED_SAVING['Metal']:.0%} less "
            "than cans made from new metal."
        )
        next_button("Next: energy", ENERGY, back=TRAVEL)


def energy():
    set_background(time="dusk")
    with st.container(key="panel"):
        st.title("Energy", anchor=False)
        period = ask(
            st.radio, "electricity_period", "I know my home's electricity units for one",
            ["Month", "Day"], horizontal=True,
        )
        units = ask(
            st.number_input, "electricity",
            f"Units (kWh) your whole home uses in one {period.lower()}",
            min_value=0.0, step=1.0, format="%.1f",
        )
        st.caption(
            "Your electricity bill shows the units used. If it covers two months, enter half."
        )
        if units and answers["people"] > 1:
            share = per_day(units, period) / answers["people"]
            st.info(f"Shared by {answers['people']} people, that is about {share:,.1f} units a day each.")
        if answers["transport"] in FUELS and answers["power"] == "Electric":
            st.caption(
                "Leave out the units you use to charge your vehicle. They are "
                "already counted under travel."
            )
        cooking = ask(
            st.multiselect, "cooking", "What do you cook on?",
            ["LPG cylinder", "Piped gas (PNG)", "Induction or electric stove", "Microwave or oven"],
            placeholder="Choose any that apply",
        )
        if "LPG cylinder" in cooking:
            ask(
                st.slider, "cylinder_days", "How many days does one 14.2 kg cylinder last?",
                min_value=10, max_value=180,
            )
        if "Piped gas (PNG)" in cooking:
            ask(
                st.number_input, "png_scm", "Piped gas on one month's bill (SCM)",
                min_value=0.0, step=1.0, format="%.1f",
            )
        ask(
            st.radio, "water_heating", "How do you heat water for bathing?",
            ["Electric geyser", "Gas", "Solar", "I don't heat it"], horizontal=True,
        )
        ask(
            st.radio, "efficient", "Do you look for energy-saving devices when you buy?",
            ["Yes", "Sometimes", "No"], horizontal=True,
        )
        ask(
            st.slider, "screen_hours", "Hours a day in front of a computer or TV",
            min_value=0, max_value=24,
        )
        ask(
            st.slider, "internet_hours", "Hours a day on the internet",
            min_value=0, max_value=24,
        )
        did_you_know(
            "Of the electricity used to stream video, about 72% goes to the screen you "
            "watch on. The rest runs the network and data centres (International Energy "
            "Agency, 2020)."
        )
        next_button("Next: consumption", CONSUMPTION, back=WASTE, problem=missing_energy())


def consumption():
    set_background(time="noon")
    with st.container(key="panel"):
        st.title("Consumption", anchor=False)
        ask(
            st.radio, "bath_often", "How often do you bathe?",
            list(BATHS_PER_DAY), horizontal=True,
        )
        bath = ask(
            st.radio, "bath_type", "Do you use a shower or a bucket?",
            ["Shower", "Bucket"], horizontal=True,
        )
        if bath == "Shower":
            ask(
                st.slider, "shower_minutes", "How many minutes is one shower?",
                min_value=1, max_value=30,
            )
        ask(
            st.slider, "clothes", "How many new clothes do you buy in one month?",
            min_value=0, max_value=20,
        )
        st.caption("Your groceries are already counted through your diet.")
        did_you_know(
            "Five minutes under a shower uses about 50 litres of water. A bucket bath "
            "uses about 20."
        )
        next_button("Submit", RESULT, back=ENERGY, problem=missing_consumption())


def result():
    missing = [
        page
        for page, problem in (
            (PERSONAL, missing_personal()),
            (TRAVEL, missing_travel()),
            (ENERGY, missing_energy()),
            (CONSUMPTION, missing_consumption()),
        )
        if problem
    ]
    if missing:
        set_background(time="dawn")
        with st.container(key="panel"):
            st.title("Almost there", anchor=False)
            st.write("Your result needs a few more answers.")
            for page in missing:
                if st.button(f"Finish {page.title}", type="primary", width="stretch"):
                    st.switch_page(page)
        return

    parts = calculate_carbon_footprint(answers)
    daily = sum(parts.values())
    band = impact_band(daily)
    haze = {"Low": 0.0, "Moderate": 0.45, "High": 0.85}[band]
    set_background(time="noon", vehicle=answers["transport"], haze=haze)
    with st.container(key="result"):
        heading, choice = st.columns([3, 2], vertical_alignment="center")
        heading.title("Your carbon footprint", anchor=False)
        with choice:
            period = ask(
                st.radio, "result_period", "Show the result for one",
                ["Day", "Month", "Year"], horizontal=True,
            )
        show_pie(parts, period)
        show_band(daily, band)
        st.subheader("Suggestions for you", anchor=False)
        show_suggestions(build_suggestions(answers), period)
        show_trees(daily)
        with st.expander("How is this calculated?"):
            st.markdown(METHOD)
        back, restart = st.columns(2)
        if back.button("Change my answers", width="stretch"):
            st.switch_page(PERSONAL)
        if restart.button("Start again", width="stretch"):
            st.session_state["answers"] = dict(BLANK)
            st.switch_page(HOME)


# ---------------- LAYOUT ----------------
HOME = st.Page(home, title="Home", default=True)
PERSONAL = st.Page(personal, title="Personal", url_path="personal")
TRAVEL = st.Page(travel, title="Travel", url_path="travel")
WASTE = st.Page(waste, title="Waste", url_path="waste")
ENERGY = st.Page(energy, title="Energy", url_path="energy")
CONSUMPTION = st.Page(consumption, title="Consumption", url_path="consumption")
RESULT = st.Page(result, title="Result", url_path="result")
PAGES = [HOME, PERSONAL, TRAVEL, WASTE, ENERGY, CONSUMPTION, RESULT]

current = st.navigation(PAGES, position="hidden")
st.html(Path(__file__).with_name("style.css"))
with st.container(key="menu", horizontal=True):
    for page in PAGES:
        # The current page gets its own key so the stylesheet can highlight it.
        with st.container(key="menu_current" if page is current else None, width="content"):
            st.page_link(page, label="EcoTrack" if page is HOME else page.title)
current.run()
st.html('<p class="credit">© 2026 Varun Jindal</p>')
