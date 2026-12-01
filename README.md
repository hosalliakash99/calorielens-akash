# CalorieLens AI — In Collaboration with Akash

A complete mini project for **Food Recognition, Calorie Estimation (800+ Foods), Adaptive More/Less Food Instructions, Live Analytics Graphs, and BMI Tracking**.

## Key Features
- **Full Account Creation & Login (No Demo Account):** Register your own personal account with Full Name, Username, Email, Password + Confirm Password, and initial Body/BMI Profile (Weight, Height, Age, Gender, Activity, Goal). Passwords are securely hashed with Werkzeug and stored in SQLite.
- **800+ Foods Database & Live Search:** Includes 800 distinct Indian & global dishes with serving sizes, calories, protein, carbs, fat, fiber, and searchable `/api/foods` catalog filtering.
- **Direct Auto-Launch:** Running `python app.py` or double-clicking `Start_CalorieLens_Akash.bat` starts the local server and automatically opens `http://127.0.0.1:5050/` in your web browser.
- **Custom Calorie Background Logo:** Layered SVG calorie emblem (`static/images/calorie_bg_logo.svg`) and brand badge (`static/images/brand_logo.svg`) highlighting **In Collaboration with Akash**.
- **Food Recognition & More/Less Instructions:** Upload a food image (or test sample foods / 800+ catalog dishes) with portion scaling (`0.5x–2.0x`). Automatically detects if calories are **MORE** (gives portion cut, swap, next-meal & walk-burn instructions) or **LESS** (gives healthy calorie/protein add-on instructions).
- **Interactive Graphs & BMI Calculator:** Live 7-day calorie vs. target bar/line graph, today's macro donut chart, BMI trend chart, and visual BMI gauge.

## How to Run
```powershell
cd C:\Users\akash\.gemini\antigravity\scratch\calorielens-akash
python app.py
```
Or double-click `Start_CalorieLens_Akash.bat`. On first launch, click **Create Account** to register your personal account and sign in.
