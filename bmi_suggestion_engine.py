"""BMI calculator and adaptive More/Less Calorie Food Instruction engine."""

from nutrition_db import FOOD_BY_ID

ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
}

MEAL_SHARES = {
    "Breakfast": 0.22,
    "Lunch": 0.28,
    "Snack": 0.10,
    "Dinner": 0.25,
}


def calculate_bmi_profile(
    weight_kg: float,
    height_cm: float,
    age: int = 22,
    gender: str = "male",
    activity_level: str = "moderate",
    goal: str = "maintain",
) -> dict:
    """Compute BMI, health category, BMR, TDEE, and daily calorie target."""
    weight_kg = max(25.0, min(250.0, float(weight_kg)))
    height_cm = max(100.0, min(240.0, float(height_cm)))
    age = max(12, min(100, int(age)))
    height_m = height_cm / 100.0

    bmi = round(weight_kg / (height_m ** 2), 1)
    if bmi < 18.5:
        category = "Underweight"
        bmi_color = "info"
        bmi_tip = "Focus on nutrient-dense calorie surplus with complex carbs, healthy fats, and steady protein."
    elif bmi < 25.0:
        category = "Normal Weight"
        bmi_color = "success"
        bmi_tip = "Great balance! Maintain consistent meal timing, fiber, and daily movement."
    elif bmi < 30.0:
        category = "Overweight"
        bmi_color = "warning"
        bmi_tip = "Aim for a gentle calorie deficit, high-fiber vegetables, and lean protein to stay full."
    else:
        category = "Obese"
        bmi_color = "danger"
        bmi_tip = "Prioritize portion control, whole foods, zero sugary drinks, and gradual daily walking."

    min_healthy_kg = round(18.5 * (height_m ** 2), 1)
    max_healthy_kg = round(24.9 * (height_m ** 2), 1)

    # Mifflin-St Jeor BMR
    gender_offset = 5 if str(gender).lower() == "male" else -161
    bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + gender_offset
    multiplier = ACTIVITY_MULTIPLIERS.get(activity_level, 1.55)
    tdee = round(bmr * multiplier)

    goal_norm = (goal or "maintain").lower()
    if goal_norm == "lose":
        daily_target = max(1200, tdee - 450)
    elif goal_norm == "gain":
        daily_target = tdee + 400
    else:
        daily_target = tdee

    return {
        "weight_kg": round(weight_kg, 1),
        "height_cm": round(height_cm, 1),
        "age": age,
        "gender": gender,
        "activity_level": activity_level,
        "goal": goal_norm,
        "bmi": bmi,
        "bmi_category": category,
        "bmi_color": bmi_color,
        "bmi_tip": bmi_tip,
        "healthy_weight_range": f"{min_healthy_kg} - {max_healthy_kg} kg",
        "bmr": round(bmr),
        "tdee": tdee,
        "daily_calorie_target": daily_target,
    }


def generate_food_instructions(
    food_calories: int,
    meal_type: str,
    daily_target: int,
    consumed_today: int,
    bmi_category: str = "Normal Weight",
    goal: str = "maintain",
    food_id: str | None = None,
    custom_swap: str = "",
    custom_boost: str = "",
) -> dict:
    """
    Compare recognized meal calories against both meal target and remaining daily budget.
    Return clear food instructions when calories are MORE, LESS, or BALANCED.
    """
    share = MEAL_SHARES.get(meal_type, 0.30)
    meal_target = max(180, round(daily_target * share))
    projected_total = consumed_today + food_calories
    remaining_after = daily_target - projected_total
    delta_meal = food_calories - meal_target

    catalog_item = FOOD_BY_ID.get(food_id or "", {})
    swap_hint = custom_swap or catalog_item.get(
        "high_cal_swap",
        "Reduce fried/creamy toppings by 30% and pair with cucumber, tomato, or leafy greens.",
    )
    boost_hint = custom_boost or catalog_item.get(
        "low_cal_boost",
        "Add 1 boiled egg or 100g paneer/curd plus a handful of roasted nuts (+160 kcal).",
    )

    upper_limit = round(meal_target * 1.10)
    lower_limit = round(meal_target * 0.78)

    if food_calories > upper_limit or remaining_after < -150:
        status = "MORE"
        severity = "high"
        excess = max(delta_meal, max(0, -remaining_after))
        walk_minutes = max(12, round(excess / 5.2))
        recommended_share_pct = max(45, min(85, round((meal_target / max(1, food_calories)) * 100)))

        headline = f"High Calorie Alert (+{max(0, delta_meal)} kcal above {meal_type} target)"
        summary = (
            f"This meal provides {food_calories} kcal compared to your recommended {meal_type.lower()} "
            f"target of {meal_target} kcal."
        )
        instructions = [
            f"Portion Instruction: Eat around {recommended_share_pct}% of this serving now and save the rest to stay near {meal_target} kcal.",
            f"Smart Food Swap: {swap_hint}",
            f"Next Meal Adjustment: Keep your next meal light (~{max(280, round((daily_target - projected_total) if remaining_after > 280 else meal_target * 0.7))} kcal) using steamed veggies, clear soup, or dal.",
            f"Activity Offset: A brisk {walk_minutes}-minute walk or 15 minutes of cycling burns ~{excess} kcal.",
        ]
        if bmi_category in ("Overweight", "Obese") or goal == "lose":
            instructions.append(
                "Weight-Loss Priority: Drink 1 glass of water 15 minutes before eating and avoid sugary beverages with this meal."
            )

    elif food_calories < lower_limit:
        status = "LESS"
        severity = "low"
        deficit = meal_target - food_calories
        headline = f"Low Calorie Notice (-{deficit} kcal below {meal_type} target)"
        summary = (
            f"This meal provides {food_calories} kcal, which is lighter than your {meal_type.lower()} "
            f"target of {meal_target} kcal and may leave you hungry soon."
        )
        instructions = [
            f"Calorie Booster Instruction: {boost_hint}",
            f"Energy Balance: Add ~{min(300, deficit)} kcal from healthy protein and complex carbs (oats, curd, sprouts, banana, or nuts).",
            "Avoid Refined Junk: Do not fill the calorie gap with biscuits, chips, or sugary drinks.",
        ]
        if bmi_category == "Underweight" or goal == "gain":
            instructions.append(
                "Healthy Gain Tip: Include 1 tsp ghee/olive oil or a banana-peanut butter shake within 2 hours."
            )
    else:
        status = "BALANCED"
        severity = "optimal"
        headline = f"Balanced Calorie Range ({food_calories} kcal vs {meal_target} kcal target)"
        summary = (
            f"Well proportioned! This meal fits neatly within your {meal_type.lower()} allowance "
            f"({lower_limit}-{upper_limit} kcal)."
        )
        instructions = [
            "Portion Instruction: Enjoy the full standard serving mindfully without skipping greens or water.",
            "Digestion & Hydration: Sip lukewarm water 30 minutes after the meal for smooth digestion.",
            f"Daily Budget Check: You will have {max(0, remaining_after)} kcal remaining for the rest of the day.",
        ]

    return {
        "status": status,  # MORE | LESS | BALANCED
        "severity": severity,  # high | low | optimal
        "headline": headline,
        "summary": summary,
        "meal_target": meal_target,
        "food_calories": food_calories,
        "delta_from_meal_target": delta_meal,
        "projected_daily_total": projected_total,
        "remaining_daily_budget": remaining_after,
        "instructions": instructions,
    }
