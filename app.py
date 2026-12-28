"""EcoTrack: estimate a daily carbon footprint from four answers."""

from pathlib import Path

import streamlit as st

from emissions import (
    DIET_KG_PER_DAY,
    ELECTRICITY_KG_PER_KWH,
    TRANSPORT_KG_PER_KM,
    calculate_carbon_footprint,
)
from scene import as_data_uri, landscape

st.set_page_config(page_title="EcoTrack", page_icon="🌱", layout="wide")

TRANSPORT_NOTES = {
    "Car": "Any car, driving alone or sharing",
    "Bike": "Motorbike or scooter",
    "Public Transport": "Bus",
    "Walking": "On foot or by bicycle",
}
DIET_NOTES = {
    "Vegetarian": "Dairy or eggs, no meat or fish",
    "Non-Vegetarian": "Meat or fish on a usual day",
    "Vegan": "Nothing from animals",
}
BLANK = {"transport": None, "distance": 0.0, "electricity": 0.0, "diet": None}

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


def next_button(label, page, back=None):
    left, right = st.columns([1, 2])
    if back and left.button("Back", width="stretch"):
        st.switch_page(back)
    if right.button(label, type="primary", width="stretch"):
        st.switch_page(page)


# ---------------- PAGES ----------------
def home():
    set_background(time="dawn", vehicle="Public Transport")
    with st.container(key="panel"):
        st.title("How much carbon does your day use?", anchor=False)
        st.write(
            "Tell EcoTrack how you travel, how much electricity you use and what "
            "you eat. It estimates your daily footprint and shows which of the "
            "three matters most."
        )
        if st.button("Start with travel", type="primary", width="stretch"):
            st.switch_page(TRAVEL)


def travel():
    # Read the choice before drawing, so the vehicle on the road matches it.
    chosen = st.session_state.get("input_transport", answers["transport"])
    set_background(time="dawn", vehicle=chosen)
    with st.container(key="panel"):
        st.title("How do you get around?", anchor=False)
        ask(
            st.radio, "transport", "Your main transport",
            list(TRANSPORT_KG_PER_KM), captions=list(TRANSPORT_NOTES.values()),
        )
        ask(
            st.number_input, "distance", "Distance on a usual day (km)",
            min_value=0.0, step=1.0, format="%.1f",
            help="Count both ways, there and back.",
        )
        next_button("Next: electricity", ELECTRICITY, back=HOME)


def electricity():
    set_background(time="dusk")
    with st.container(key="panel"):
        st.title("How much electricity do you use?", anchor=False)
        ask(
            st.number_input, "electricity", "Electricity on a usual day (kWh)",
            min_value=0.0, step=0.5, format="%.1f",
        )
        st.caption(
            "One unit on your electricity bill is 1 kWh. Divide the month's units "
            "by 30 to get a daily figure: 150 units a month is 5 kWh a day."
        )
        next_button("Next: food", FOOD, back=TRAVEL)


def food():
    set_background(time="noon")
    with st.container(key="panel"):
        st.title("What do you usually eat?", anchor=False)
        ask(
            st.radio, "diet", "Your diet",
            list(DIET_NOTES), captions=list(DIET_NOTES.values()),
        )
        next_button("See my result", RESULT, back=ELECTRICITY)


def result():
    missing = [
        (page, label)
        for name, page, label in (
            ("transport", TRAVEL, "Choose your transport"),
            ("diet", FOOD, "Choose your diet"),
        )
        if answers[name] is None
    ]
    if missing:
        set_background(time="dawn")
        with st.container(key="panel"):
            st.title("Almost there", anchor=False)
            st.write("Your result needs these answers first.")
            for page, label in missing:
                if st.button(label, type="primary", width="stretch"):
                    st.switch_page(page)
        return

    total = calculate_carbon_footprint(**answers)
    if round(total, 1) < 5:
        band, colour, haze = "Low impact", "#7DBB6E", 0.0
        summary = "Low impact. The air stays clear."
    elif round(total, 1) < 10:
        band, colour, haze = "Moderate impact", "#F0C137", 0.45
        summary = "Moderate impact. The haze is starting to build."
    else:
        band, colour, haze = "High impact", "#EE8A5B", 0.85
        summary = "High impact. This is what thick haze looks like."

    set_background(time="noon", vehicle=answers["transport"], haze=haze)
    with st.container(key="result"):
        stone, detail = st.columns([2, 3], gap="large", vertical_alignment="center")
        stone.html(
            f'<div class="milestone"><div style="background:{colour}">{band}</div>'
            f"<strong>{total:.1f}</strong><span>kg CO₂e<br>per day</span></div>"
        )
        with detail:
            st.title("Your daily footprint", anchor=False)
            st.write(summary)
            show_breakdown()
        show_changes(total)
        with st.expander("How is this calculated?"):
            st.markdown(
                "Distance × a transport factor, plus electricity × a grid factor, "
                "plus a daily figure for your diet.\n\n"
                "- **Transport:** UK Government conversion factors 2026\n"
                "- **Electricity:** India grid average for 2025-26, Central "
                "Electricity Authority\n"
                "- **Diet:** Scarborough et al. (2014), a UK study\n\n"
                "Below 5 kg is low, 5 to 10 kg is moderate, and 10 kg or more is "
                "high. EcoTrack sets these bands; they are not an official scale. "
                "The factors are averages, so treat the result as a rough estimate."
            )
        back, restart = st.columns(2)
        if back.button("Change my answers", width="stretch"):
            st.switch_page(TRAVEL)
        if restart.button("Start again", width="stretch"):
            st.session_state["answers"] = dict(BLANK)
            st.switch_page(HOME)


def show_breakdown():
    parts = {
        "Travel": TRANSPORT_KG_PER_KM[answers["transport"]] * answers["distance"],
        "Electricity": ELECTRICITY_KG_PER_KWH * answers["electricity"],
        "Food": DIET_KG_PER_DAY[answers["diet"]],
    }
    largest = max(parts.values())
    st.html(
        '<div class="bars">'
        + "".join(
            f'<div class="bar"><span>{name}</span><i><b style="width:{kg / largest:.1%}"></b></i>'
            f"<span>{kg:.1f} kg</span></div>"
            for name, kg in parts.items()
        )
        + "</div>"
    )


def show_changes(total):
    """List the swaps that would cut this person's footprint, largest first."""
    swaps = []
    if answers["transport"] in ("Car", "Bike"):
        swaps.append(("Take the bus for the same distance", {"transport": "Public Transport"}))
    if answers["electricity"] >= 1:
        swaps.append(("Use 1 kWh less electricity", {"electricity": answers["electricity"] - 1}))
    if answers["diet"] == "Non-Vegetarian":
        swaps.append(("Eat vegetarian for the day", {"diet": "Vegetarian"}))
    savings = [
        (total - calculate_carbon_footprint(**{**answers, **change}), text)
        for text, change in swaps
    ]
    savings = sorted((s for s in savings if s[0] >= 0.05), reverse=True)
    if savings:
        st.subheader("What would bring it down", anchor=False)
        st.html(
            '<div class="swaps">'
            + "".join(f"<div><span>{text}</span><b>−{kg:.1f} kg</b></div>" for kg, text in savings)
            + "</div>"
        )


# ---------------- LAYOUT ----------------
HOME = st.Page(home, title="Home", default=True)
TRAVEL = st.Page(travel, title="Travel", url_path="travel")
ELECTRICITY = st.Page(electricity, title="Electricity", url_path="electricity")
FOOD = st.Page(food, title="Food", url_path="food")
RESULT = st.Page(result, title="Result", url_path="result")
PAGES = [HOME, TRAVEL, ELECTRICITY, FOOD, RESULT]

current = st.navigation(PAGES, position="hidden")
st.html(Path(__file__).with_name("style.css"))
with st.container(key="menu", horizontal=True):
    for page in PAGES:
        # The current page gets its own key so the stylesheet can highlight it.
        with st.container(key="menu_current" if page is current else None, width="content"):
            st.page_link(page, label="EcoTrack" if page is HOME else page.title)
current.run()
st.html('<p class="credit">© 2026 Varun Jindal</p>')
