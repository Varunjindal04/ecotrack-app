"""Draws the parts of the Result page."""

import math

import streamlit as st

from emissions import DAYS_IN, KG_PER_TREE_10_YEARS
from scene import as_data_uri

COLOURS = {
    "Travel": "#1F8A70",
    "Energy": "#E0A21B",
    "Food": "#4A6FC4",
    "Waste": "#D1603D",
    "Consumption": "#8A5BB5",
}

FOOTPRINT = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 160" width="100" height="160">
<g fill="#FFF"><path d="M27 62C25 44 40 38 55 40C74 42 82 56 78 74C75 88 66 94 67 108C68 122 72 130 67 142C62 154 44 156 37 144C30 132 36 118 34 102C33 88 28 78 27 62Z"/>
<ellipse cx="33" cy="22" rx="11" ry="14"/><circle cx="52" cy="22" r="8"/><circle cx="67" cy="27" r="7"/>
<circle cx="79" cy="36" r="6"/><circle cx="87" cy="47" r="5"/></g></svg>"""


def kilograms(value):
    return f"{value:,.0f}" if value >= 100 else f"{value:,.1f}"


def show_pie(parts, period):
    """Show the total, a pie chart of its parts and the figures beside it."""
    days = DAYS_IN[period]
    total = sum(parts.values())
    slices, labels, turn = [], "", 0.0
    for name, kg in parts.items():
        end = turn + kg / total * 360
        gap = min(1.6, (end - turn) / 2)
        slices += [
            f"{COLOURS[name]} {turn:.1f}deg {end - gap:.1f}deg",
            f"#FFF {end - gap:.1f}deg {end:.1f}deg",
        ]
        if kg / total >= 0.05:  # smaller slices are named in the list only
            angle = math.radians((turn + end) / 2)
            x, y = 50 + 54 * math.sin(angle), 50 - 56 * math.cos(angle)
            side = "right" if x >= 50 else "left"
            labels += f'<span class="{side}" style="left:{x:.1f}%;top:{y:.1f}%">{name}</span>'
        turn = end
    rows = "".join(
        f'<div class="part"><i style="background:{COLOURS[name]}"></i><span>{name}</span>'
        f"<b>{kilograms(kg * days)} kg</b><em>{kg / total:.0%}</em></div>"
        for name, kg in parts.items()
    )
    heading = {"Day": "Daily", "Month": "Monthly", "Year": "Yearly"}[period]
    st.html(
        f'<div class="total"><span>{heading} emission</span>'
        f"<strong>{kilograms(total * days)} <small>kg CO₂e</small></strong></div>"
        '<div class="chart"><div class="pie">'
        f'<div style="background:conic-gradient({",".join(slices)})">'
        f'<img src="{as_data_uri(FOOTPRINT)}" alt=""></div>{labels}</div>'
        f'<div class="parts">{rows}</div></div>'
    )


def show_band(daily, band):
    """Mark the daily total on a scale of the three bands."""
    position = min(daily / 15, 0.985)
    st.html(
        f'<div class="band"><p><b>{band} impact.</b> You are at {daily:.1f} kg a day.</p>'
        '<div class="scale"><i class="low"></i><i class="moderate"></i><i class="high"></i>'
        f'<u style="left:{position:.1%}"></u></div>'
        '<div class="ticks"><span>Low, below 5 kg</span><span>Moderate, 5 to 10 kg</span>'
        "<span>High, 10 kg or more</span></div></div>"
    )


def show_suggestions(tips, period):
    days = DAYS_IN[period]
    for number, (icon, text, saved) in enumerate(tips):
        with st.container(key=f"tip_{number}", horizontal=True, vertical_alignment="center"):
            st.markdown(f":material/{icon}:", width="content")
            st.markdown(text, width="stretch")
            if saved * days >= 0.05:
                st.markdown(f"**−{kilograms(saved * days)} kg** a {period.lower()}", width="content")


def show_trees(daily):
    trees = max(1, round(daily * DAYS_IN["Month"] / KG_PER_TREE_10_YEARS))
    st.html(
        f'<p class="trees">You owe nature <b>{trees} tree{"s" if trees > 1 else ""}</b> for '
        "each month like this. That many trees, planted and grown for 10 years, would "
        "absorb it.</p>"
    )


METHOD = f"""
Each answer is multiplied by a published average. Anything your home shares, such as
electricity, gas and waste, is divided by the number of people. A month is 30 days.

**Travel**
- Cars: UK Government conversion factors 2026, average car. Electric cars are charged
  from the Indian grid.
- Bikes and scooters: ICCT figures for India, 2021. CNG bikes use Autocar India's city
  test of the Bajaj Freedom 125.
- Buses: India GHG Program, city bus, per passenger.
- Flights: UK factors, counting 1,150 km for a flight within India (about Delhi to
  Mumbai) and 5,000 km for a flight abroad.

**Energy**
- Electricity: India grid average for 2025-26, Central Electricity Authority.
- LPG and piped gas: UK factors for burning each fuel.
- Internet: International Energy Agency, for networks and data centres. Your screens and
  geyser are already on your electricity bill, so they are not added again.

**Food**
- Diet: Scarborough et al. (2014), a UK study, for 2,000 kcal a day. EcoTrack scales it
  to the energy you need, from ICMR-NIN's 2020 figures for sex, weight and activity.

**Waste and consumption**
- Waste: UK factor for household waste in landfill.
- Clothes: UK factor for new clothing, counting 300 g a garment.
- Bathing: UK factors for supplying and treating water, at 10 litres a minute for a
  shower and 20 litres for a bucket.

**Trees:** US Environmental Protection Agency, {KG_PER_TREE_10_YEARS} kg for a city tree over 10 years.

Below 5 kg a day is low, 5 to 10 kg is moderate, and 10 kg or more is high. EcoTrack
sets these bands; they are not an official scale. Treat the result as a rough estimate.
"""
