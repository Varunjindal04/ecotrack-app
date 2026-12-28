# 🌱 EcoTrack: Smart Carbon Footprint Calculator & Analysis System

----

## 📌 About the Project

EcoTrack is a web application that helps users estimate their daily carbon emissions based on their lifestyle habits.

With rising global carbon emissions, it is important for individuals to understand how their everyday activities—such as transportation, energy usage, and food consumption—impact the environment.

This project allows users to:
- Calculate their carbon footprint  
- Understand their environmental impact  
- Get awareness about sustainable living  

---

## 🚀 Features

- 📊 Calculate daily carbon emissions  
- 🧠 Based on user lifestyle inputs  
- 📈 Low, moderate or high impact rating  
- 🌱 Promotes eco-friendly awareness  
- 🖥️ Simple and user-friendly interface  

---

## 🛠️ Tech Stack

- Python  
- Streamlit  

---

## ▶️ How to Use

Open the live app: https://ecotrack-varunjindal.streamlit.app/

Enter your transport, distance, electricity use and diet, then select **Calculate Carbon Footprint**.

To run it on your own computer:

```
pip install -r requirements.txt
streamlit run app.py
```

---

## 📐 Emission Factors

| Input | Factor | Source |
|---|---|---|
| Car | 0.166 kg CO₂e per km | UK Government conversion factors 2026 |
| Bike (motorbike) | 0.114 kg CO₂e per km | UK Government conversion factors 2026 |
| Public transport (local bus) | 0.102 kg CO₂e per km | UK Government conversion factors 2026 |
| Walking | 0 | |
| Electricity | 0.675 kg CO₂ per kWh | India grid average 2025-26, Central Electricity Authority, v22.0 |
| Non-vegetarian diet | 5.63 kg CO₂e per day | [Scarborough et al. (2014)](https://pmc.ncbi.nlm.nih.gov/articles/PMC4372775/), medium meat-eaters |
| Vegetarian diet | 3.81 kg CO₂e per day | Same study |
| Vegan diet | 2.89 kg CO₂e per day | Same study |

The results are rough estimates. The transport and diet figures are UK averages.

---

## 👨‍💻 Author

**Varun Jindal**

- 🔗 LinkedIn: https://www.linkedin.com/in/varun-jindal-707829240/
- 💻 GitHub: https://github.com/Varunjindal04  

---

## 📌 Note

This project is created for learning and educational purposes.  
