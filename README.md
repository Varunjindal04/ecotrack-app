# 🌱 EcoTrack: Smart Carbon Footprint Calculator & Analysis System

EcoTrack estimates your personal carbon footprint from everyday habits, shows where it comes from and suggests how to bring it down.

**Try it: [ecotrack-varunjindal.streamlit.app](https://ecotrack-varunjindal.streamlit.app/)**

[![EcoTrack home page](screenshots/home.png)](https://ecotrack-varunjindal.streamlit.app/)

## Features

- **Five short input pages:** Personal, Travel, Waste, Energy and Consumption
- **Clear travel questions:** distance for a day, week or month, fuel or electric, and petrol, diesel or CNG
- **Result for a day, month or year,** with a pie chart of where it comes from
- **Low, moderate or high impact rating**
- **Personal suggestions,** with the CO₂e that each could save
- **Number of trees** needed to absorb a month of your footprint

## Screenshots

| Travel page | Result page |
|---|---|
| ![Travel page](screenshots/travel.png) | ![Result page](screenshots/result.png) |

## Run it on your computer

You need Python 3.10 or later.

```
pip install -r requirements.txt
streamlit run app.py
```

## How it works

Each answer is multiplied by a published emission factor. Anything a home shares, such as electricity, gas and waste, is divided by the number of people. The suggestions come from fixed rules applied to your answers.

| File | What it does |
|---|---|
| `app.py` | Pages, questions and navigation |
| `emissions.py` | Emission factors and the calculation |
| `suggestions.py` | Rules for the suggestions |
| `results.py` | Pie chart, impact scale and notes on the result page |
| `scene.py` | Draws the background |

### Emission factors

| Part | Factor | Source |
|---|---|---|
| Petrol, diesel, CNG car | 0.162, 0.173, 0.173 kg CO₂e per km | UK Government conversion factors 2026 |
| Electric car | 0.204 kWh per km | UK Government conversion factors 2026 |
| Petrol bike or scooter | 0.041 kg CO₂ per km | ICCT, India, 2021 |
| Electric bike or scooter | 0.039 kWh per km | ICCT, India, 2021 |
| CNG bike | 94.15 km per kg of CNG | Autocar India city test, Bajaj Freedom 125 |
| City bus | 0.015 kg CO₂ per passenger km | India GHG Program, 2015 |
| Flights | 0.128 (within India) and 0.143 (abroad) kg CO₂e per km | UK Government conversion factors 2026 |
| Electricity | 0.675 kg CO₂ per kWh | India grid average 2025-26, Central Electricity Authority |
| LPG and piped gas | 2.94 kg CO₂e per kg, 2.03 kg CO₂e per cubic metre | UK Government conversion factors 2026 |
| Internet | 0.022 kWh per hour | International Energy Agency, 2020 |
| Diet, per 2,000 kcal | 5.63 (with meat), 3.81 (vegetarian), 2.89 (vegan) kg CO₂e | [Scarborough et al. (2014)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4372775/) |
| Energy needed from food | By sex, weight and activity | ICMR-NIN, 2020 |
| Household waste | 0.497 kg CO₂e per kg | UK Government conversion factors 2026 |
| New clothes | 22.31 kg CO₂e per kg | UK Government conversion factors 2026 |
| Trees | 60 kg CO₂ per tree over 10 years | US Environmental Protection Agency |

Some values are assumptions: 1,150 km for a flight within India, 5,000 km for a flight abroad, 300 g for a garment, and the bag weights shown in the app. The impact bands (below 5 kg a day, 5 to 10 kg, and 10 kg or more) are EcoTrack's own. Results are rough estimates.

## Built with

Python and [Streamlit](https://streamlit.io/)

## Author

**Varun Jindal**

- LinkedIn: https://www.linkedin.com/in/varun-jindal-707829240/
- GitHub: https://github.com/Varunjindal04

This project was created for learning and educational purposes.
