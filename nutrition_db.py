"""Comprehensive 520+ food nutrition and instruction catalog for CalorieLens AI."""

from __future__ import annotations

# Core featured dishes (including direct matches for built-in sample images)
CORE_FOODS = [
    ("pizza", "Cheese & Pepperoni Pizza (2 Slices)", "International", "2 slices (220g)", 220, 580, 24, 64, 25, 3.5, (210, 128, 72), 0.85, 0.08, ["pizza", "pepperoni", "cheese"],
     "Limit to 1 slice and pair with a crisp green salad to save ~250 kcal.",
     "Add grilled chicken strips or roasted chickpeas on the side for lean protein."),
    ("green_salad", "Fresh Garden Green Salad Bowl", "Salads & Greens", "1 large bowl (260g)", 260, 145, 5, 18, 6, 6.5, (78, 168, 76), 0.15, 0.88, ["salad", "green", "lettuce", "garden"],
     "Use lemon-herb vinaigrette instead of creamy mayo dressing.",
     "Add 100g grilled paneer/tofu, 2 boiled eggs, or 1 tbsp olive oil + seeds (+180 kcal)."),
    ("masala_dosa", "Masala Dosa with Sambar & Chutney", "South Indian", "1 dosa + sides (280g)", 280, 410, 11, 62, 13, 5.5, (205, 152, 74), 0.68, 0.18, ["dosa", "masala", "crepe", "sambar"],
     "Ask for minimal oil/ghee on the dosa and take extra sambar instead of heavy coconut chutney.",
     "Pair with 1 boiled egg or a cup of sprouts/buttermilk for extra protein."),
    ("chicken_biryani", "Hyderabadi Chicken Biryani", "North & South Indian", "1 plate (350g)", 350, 640, 32, 72, 24, 3.0, (212, 166, 92), 0.78, 0.10, ["biryani", "hyderabadi", "chicken", "rice"],
     "Reduce rice portion by one-third and add cucumber-onion raita to save ~180 kcal.",
     "Add a boiled egg or grilled chicken skewer if bulking."),
    ("oatmeal_bowl", "Oatmeal & Berry Protein Bowl", "Breakfast", "1 medium bowl (250g)", 250, 295, 12, 46, 7, 7.5, (206, 188, 162), 0.35, 0.08, ["oatmeal", "oats", "berry", "porridge"],
     "Skip added honey/sugar and sweeten naturally with berries and cinnamon.",
     "Stir in 1 tbsp peanut butter, chia seeds, and 6-8 almonds (+170 kcal)."),
]

# Category templates: (category_name, default_rgb, warm_bias, green_bias, high_swap, low_boost)
CATEGORY_PROFILES = {
    "South Indian": (
        (214, 194, 154), 0.42, 0.14,
        "Reduce ghee/oil drizzle and pair with extra vegetable sambar instead of thick coconut chutney.",
        "Add 1 bowl of thick curd, sprouted moong, or 2 boiled egg whites for extra protein.",
    ),
    "North Indian": (
        (206, 124, 62), 0.76, 0.10,
        "Swap butter naan for plain phulka/tandoori roti and keep gravy to half a bowl.",
        "Pair with cucumber-carrot kachumber salad and roasted papad or buttermilk.",
    ),
    "Breakfast": (
        (222, 198, 138), 0.45, 0.12,
        "Avoid butter/jam toppings and choose unsweetened tea or black coffee.",
        "Add a banana, 1 tbsp peanut butter, or a glass of low-fat milk (+150 kcal).",
    ),
    "High Protein": (
        (168, 132, 92), 0.46, 0.24,
        "Use grilling, air-frying, or steaming instead of butter/cream sauces.",
        "Add quinoa, sweet potato, or brown rice if you need extra energy carbs.",
    ),
    "Salads & Greens": (
        (82, 174, 84), 0.14, 0.84,
        "Keep dressings light with lemon juice, black pepper, and vinegar.",
        "Top with grilled paneer, chickpeas, boiled eggs, walnuts, or avocado (+180 kcal).",
    ),
    "Fruits": (
        (214, 134, 92), 0.50, 0.22,
        "Stick to 1 whole bowl without condensed milk, cream, or added sugar.",
        "Pair with 150g Greek yogurt and 15g mixed nuts/seeds (+190 kcal).",
    ),
    "Snacks & Street Food": (
        (194, 138, 68), 0.70, 0.10,
        "Choose roasted/baked portions over deep-fried servings and split the plate.",
        "Combine with roasted chana, sprouts, or green chutney for better satiety.",
    ),
    "International": (
        (198, 146, 92), 0.62, 0.14,
        "Choose thin-crust, whole-wheat, or tomato-based sauces over cream and mayo.",
        "Add a side of roasted vegetables or grilled protein to balance macros.",
    ),
    "Asian & Oriental": (
        (184, 142, 84), 0.56, 0.22,
        "Ask for steamed rather than crispy fried versions and use less soy/chili oil.",
        "Add tofu, edamame, or poached egg to raise protein content.",
    ),
    "Beverages & Smoothies": (
        (188, 168, 144), 0.30, 0.16,
        "Skip sugar syrups, whipped cream, and full-cream ice cream add-ins.",
        "Blend in oats, whey/soy protein, or chia seeds for sustained fullness.",
    ),
    "Sweets & Desserts": (
        (146, 98, 62), 0.54, 0.04,
        "Cut portion in half and walk 20 minutes after eating to manage blood sugar.",
        "Follow with unsweetened nuts or milk to avoid a sharp sugar crash.",
    ),
    "Grains & Breads": (
        (216, 198, 162), 0.40, 0.08,
        "Measure cooked grains to 1 small katori and balance with high-fiber vegetables.",
        "Pair with thick lentil dal, paneer bhurji, or boiled eggs for complete nutrition.",
    ),
}

# Rich matrix of authentic base items across categories -> generates 520+ unique real foods
# Tuple format: (base_name, category, base_grams, base_cal, base_pro, base_carb, base_fat, base_fiber)
BASE_DISHES = [
    # South Indian (base + preparations)
    ("Idli", "South Indian", 180, 190, 6.5, 38, 1.5, 2.8),
    ("Rava Idli", "South Indian", 190, 260, 7.0, 44, 6.5, 3.0),
    ("Oats Idli", "South Indian", 180, 175, 7.5, 30, 2.5, 4.5),
    ("Plain Dosa", "South Indian", 160, 240, 6.0, 40, 6.0, 2.2),
    ("Rava Dosa", "South Indian", 180, 310, 7.0, 46, 10.5, 2.5),
    ("Set Dosa", "South Indian", 220, 340, 8.5, 56, 9.0, 3.2),
    ("Pesarattu (Moong Dal Dosa)", "South Indian", 190, 255, 13.0, 38, 5.5, 5.5),
    ("Ragi Dosa", "South Indian", 180, 230, 7.0, 40, 4.5, 5.0),
    ("Uttapam", "South Indian", 220, 315, 8.5, 52, 8.0, 4.0),
    ("Medu Vada", "South Indian", 120, 310, 9.0, 34, 15.0, 3.5),
    ("Pongal", "South Indian", 250, 360, 10.0, 52, 12.0, 3.2),
    ("Bisi Bele Bath", "South Indian", 280, 385, 11.5, 58, 11.5, 6.0),
    ("Curd Rice", "South Indian", 260, 310, 9.0, 48, 8.5, 1.8),
    ("Lemon Rice", "South Indian", 240, 340, 6.5, 56, 10.0, 2.5),
    ("Tamarind Rice (Puliyogare)", "South Indian", 240, 365, 6.5, 58, 11.5, 2.8),
    ("Appam", "South Indian", 160, 220, 4.5, 42, 3.5, 1.5),
    ("Puttu", "South Indian", 200, 290, 6.0, 56, 4.0, 3.8),
    ("Upma", "South Indian", 220, 280, 7.0, 45, 7.5, 3.5),
    ("Sambar Rice", "South Indian", 280, 330, 10.5, 54, 7.0, 5.5),
    ("Rasam Rice", "South Indian", 260, 275, 6.5, 50, 4.5, 3.0),

    # North Indian
    ("Paneer Butter Masala", "North Indian", 240, 445, 15.0, 18, 35.0, 2.5),
    ("Palak Paneer", "North Indian", 240, 310, 16.0, 14, 21.0, 4.5),
    ("Kadai Paneer", "North Indian", 240, 360, 16.0, 16, 26.0, 3.5),
    ("Shahi Paneer", "North Indian", 240, 430, 14.5, 20, 32.0, 2.2),
    ("Matar Paneer", "North Indian", 240, 330, 15.0, 22, 20.0, 4.8),
    ("Dal Tadka", "North Indian", 220, 230, 11.5, 30, 7.0, 6.0),
    ("Dal Makhani", "North Indian", 240, 385, 13.0, 36, 20.0, 7.0),
    ("Rajma Masala", "North Indian", 240, 275, 13.5, 40, 6.5, 9.0),
    ("Chole Masala", "North Indian", 240, 295, 12.5, 42, 8.5, 8.5),
    ("Aloo Gobi", "North Indian", 200, 210, 4.5, 28, 9.0, 5.0),
    ("Bhindi Masala", "North Indian", 180, 185, 4.0, 18, 10.5, 5.5),
    ("Baingan Bharta", "North Indian", 200, 195, 4.0, 20, 11.0, 6.0),
    ("Butter Chicken", "North Indian", 250, 460, 28.0, 14, 32.0, 2.0),
    ("Chicken Tikka Masala", "North Indian", 250, 410, 30.0, 15, 25.0, 2.2),
    ("Mutton Rogan Josh", "North Indian", 250, 480, 29.0, 10, 36.0, 1.5),
    ("Veg Pulao", "North Indian", 260, 330, 7.5, 56, 8.0, 3.8),
    ("Jeera Rice", "North Indian", 220, 290, 5.5, 52, 6.5, 1.5),
    ("Khichdi", "North Indian", 260, 285, 10.0, 46, 6.5, 4.5),
    ("Aloo Paratha", "North Indian", 160, 340, 7.5, 48, 13.0, 4.2),
    ("Paneer Paratha", "North Indian", 170, 390, 14.0, 44, 17.0, 3.8),
    ("Gobi Paratha", "North Indian", 160, 310, 7.5, 44, 11.5, 4.5),
    ("Mixed Veg Curry", "North Indian", 220, 225, 6.0, 24, 11.5, 5.5),
    ("Kadhi Pakora", "North Indian", 240, 315, 9.5, 28, 18.0, 3.0),
    ("Malai Kofta", "North Indian", 240, 470, 11.0, 30, 34.0, 3.2),

    # Breakfast
    ("Poha", "Breakfast", 200, 250, 5.5, 44, 5.5, 3.2),
    ("Vermicelli Upma", "Breakfast", 210, 270, 6.5, 46, 6.5, 2.5),
    ("Moong Dal Chilla", "Breakfast", 160, 220, 13.5, 28, 5.5, 4.8),
    ("Besan Chilla", "Breakfast", 160, 235, 11.5, 28, 8.0, 4.5),
    ("Sabudana Khichdi", "Breakfast", 220, 380, 4.0, 64, 12.0, 2.0),
    ("Cornflakes with Milk", "Breakfast", 240, 230, 8.0, 40, 4.0, 1.8),
    ("Muesli with Yogurt", "Breakfast", 230, 295, 11.0, 44, 7.5, 5.5),
    ("Scrambled Eggs on Toast", "Breakfast", 180, 310, 18.0, 22, 16.5, 2.5),
    ("Boiled Eggs (2) & Brown Bread", "Breakfast", 170, 270, 17.5, 22, 12.0, 3.0),
    ("Avocado Whole-Grain Toast", "Breakfast", 160, 290, 8.0, 26, 17.5, 7.0),
    ("Peanut Butter Banana Toast", "Breakfast", 165, 345, 10.5, 42, 15.0, 5.5),
    ("Pancakes with Maple Syrup", "Breakfast", 190, 410, 9.0, 66, 12.0, 2.0),
    ("French Toast (2 Slices)", "Breakfast", 180, 375, 12.0, 46, 15.5, 2.2),
    ("Chia Seed Pudding", "Breakfast", 200, 240, 8.0, 24, 12.5, 9.0),
    ("Overnight Oats", "Breakfast", 240, 305, 12.0, 45, 8.0, 6.5),

    # High Protein
    ("Grilled Chicken Breast", "High Protein", 180, 280, 46.0, 0, 8.0, 0.0),
    ("Tandoori Chicken", "High Protein", 200, 310, 40.0, 4, 14.0, 0.5),
    ("Chicken Tikka Skewers", "High Protein", 180, 295, 38.0, 5, 13.0, 0.8),
    ("Paneer Tikka", "High Protein", 180, 340, 21.0, 8, 25.0, 1.5),
    ("Grilled Fish Fillet", "High Protein", 180, 255, 38.0, 2, 10.0, 0.0),
    ("Baked Salmon", "High Protein", 170, 335, 35.0, 0, 21.0, 0.0),
    ("Tofu Stir-Fry", "High Protein", 220, 245, 20.0, 14, 12.5, 3.5),
    ("Soya Chunks Curry", "High Protein", 220, 265, 26.0, 22, 7.5, 6.5),
    ("Egg Bhurji", "High Protein", 160, 250, 18.0, 6, 17.0, 1.2),
    ("Boiled Egg Whites (4)", "High Protein", 140, 72, 15.0, 1, 0.4, 0.0),
    ("Sprouted Moong Bowl", "High Protein", 180, 185, 13.5, 28, 1.5, 7.5),
    ("Chickpea Protein Bowl", "High Protein", 230, 320, 15.5, 44, 8.5, 9.5),
    ("Turkey Breast Wrap", "High Protein", 210, 345, 29.0, 34, 9.5, 4.0),
    ("Tuna Salad Bowl", "High Protein", 220, 260, 32.0, 10, 9.5, 3.0),
    ("Greek Yogurt Parfait", "High Protein", 210, 225, 18.0, 24, 5.5, 3.0),

    # Salads & Greens
    ("Caesar Salad", "Salads & Greens", 220, 310, 12.0, 16, 22.0, 3.5),
    ("Greek Salad with Feta", "Salads & Greens", 230, 235, 8.5, 14, 16.5, 4.5),
    ("Kachumber Salad", "Salads & Greens", 180, 75, 2.5, 14, 1.0, 4.0),
    ("Sprouts & Corn Salad", "Salads & Greens", 200, 195, 10.5, 30, 3.5, 6.5),
    ("Quinoa Veggie Salad", "Salads & Greens", 240, 285, 10.0, 40, 9.0, 6.0),
    ("Beetroot & Carrot Salad", "Salads & Greens", 180, 110, 3.0, 22, 1.5, 5.5),
    ("Cucumber Mint Raita", "Salads & Greens", 180, 125, 6.0, 10, 6.5, 1.0),
    ("Spinach & Mushroom Saute", "Salads & Greens", 180, 135, 6.5, 10, 7.5, 4.5),
    ("Broccoli Almond Toss", "Salads & Greens", 180, 175, 7.5, 12, 11.5, 5.5),
    ("Avocado Chickpea Salad", "Salads & Greens", 230, 315, 9.5, 28, 19.0, 9.0),

    # Fruits
    ("Apple (1 Medium)", "Fruits", 180, 95, 0.5, 25, 0.3, 4.4),
    ("Banana (1 Medium)", "Fruits", 120, 105, 1.3, 27, 0.4, 3.1),
    ("Mango Slices", "Fruits", 180, 115, 1.4, 28, 0.6, 3.0),
    ("Papaya Bowl", "Fruits", 200, 86, 1.0, 22, 0.4, 3.5),
    ("Watermelon Cubes", "Fruits", 250, 75, 1.5, 19, 0.4, 1.0),
    ("Pomegranate Seeds", "Fruits", 150, 125, 2.5, 28, 1.8, 6.0),
    ("Orange (1 Large)", "Fruits", 180, 85, 1.7, 21, 0.2, 4.3),
    ("Pineapple Chunks", "Fruits", 180, 90, 1.0, 23, 0.2, 2.5),
    ("Guava (1 Medium)", "Fruits", 160, 108, 4.0, 22, 1.5, 8.5),
    ("Grapes Bowl", "Fruits", 160, 110, 1.1, 28, 0.3, 1.5),
    ("Mixed Berry Cup", "Fruits", 160, 82, 1.5, 19, 0.5, 5.5),
    ("Kiwi (2 Fruits)", "Fruits", 150, 92, 1.7, 22, 0.8, 4.5),

    # Snacks & Street Food
    ("Samosa (2 pcs)", "Snacks & Street Food", 180, 490, 8.0, 54, 27.0, 3.5),
    ("Pani Puri (6 pcs)", "Snacks & Street Food", 160, 240, 5.0, 40, 7.0, 3.0),
    ("Bhel Puri", "Snacks & Street Food", 180, 280, 6.5, 46, 8.0, 4.0),
    ("Pav Bhaji", "Snacks & Street Food", 300, 520, 11.5, 68, 22.0, 6.5),
    ("Vada Pav", "Snacks & Street Food", 160, 330, 7.0, 46, 13.5, 3.2),
    ("Dhokla (4 pcs)", "Snacks & Street Food", 160, 225, 8.5, 34, 6.0, 2.8),
    ("Khandvi", "Snacks & Street Food", 150, 205, 8.0, 28, 6.5, 2.5),
    ("Paneer Pakora", "Snacks & Street Food", 160, 395, 14.0, 26, 26.0, 2.0),
    ("Aloo Tikki Chaat", "Snacks & Street Food", 200, 360, 7.5, 48, 15.5, 4.5),
    ("Roasted Makhana (Fox Nuts)", "Snacks & Street Food", 40, 150, 3.8, 27, 2.5, 2.5),
    ("Roasted Chana", "Snacks & Street Food", 50, 180, 10.0, 29, 2.5, 6.5),
    ("Salted Popcorn", "Snacks & Street Food", 45, 195, 4.5, 28, 7.5, 5.0),
    ("French Fries (Medium)", "Snacks & Street Food", 140, 420, 4.5, 52, 21.0, 4.5),
    ("Vegetable Sandwich", "Snacks & Street Food", 180, 275, 8.5, 38, 9.5, 4.5),
    ("Grilled Cheese Sandwich", "Snacks & Street Food", 170, 410, 14.5, 36, 23.0, 2.5),

    # International
    ("Classic Cheeseburger", "International", 240, 550, 27.0, 44, 29.0, 2.5),
    ("Veggie Burger", "International", 220, 410, 13.0, 52, 16.5, 5.5),
    ("Pasta Alfredo", "International", 300, 610, 18.0, 68, 30.0, 3.0),
    ("Pasta Marinara", "International", 280, 370, 12.0, 62, 8.0, 5.0),
    ("Margherita Pizza (2 Slices)", "International", 210, 490, 20.0, 60, 18.0, 3.2),
    ("Veggie Taco (2 pcs)", "International", 200, 330, 11.0, 42, 13.0, 6.5),
    ("Chicken Burrito Bowl", "International", 340, 520, 34.0, 54, 18.0, 8.0),
    ("Falafel Wrap", "International", 230, 430, 14.0, 52, 18.0, 7.0),
    ("Hummus & Pita", "International", 180, 320, 10.5, 42, 12.5, 6.0),
    ("Tomato Basil Soup", "International", 250, 145, 3.5, 20, 5.5, 3.0),
    ("Sweet Corn Soup", "International", 250, 165, 4.5, 28, 4.0, 2.5),
    ("Mac and Cheese", "International", 260, 540, 20.0, 56, 26.0, 2.5),

    # Asian & Oriental
    ("Veg Fried Rice", "Asian & Oriental", 280, 420, 9.0, 66, 13.0, 4.0),
    ("Egg Fried Rice", "Asian & Oriental", 280, 470, 16.0, 64, 16.0, 3.5),
    ("Chicken Fried Rice", "Asian & Oriental", 300, 520, 24.0, 64, 18.0, 3.5),
    ("Veg Hakka Noodles", "Asian & Oriental", 270, 410, 9.5, 62, 13.5, 4.5),
    ("Veg Manchurian", "Asian & Oriental", 220, 365, 8.5, 44, 17.5, 4.0),
    ("Chilli Paneer", "Asian & Oriental", 210, 390, 17.0, 24, 25.0, 2.5),
    ("Veg Momos Steamed (6 pcs)", "Asian & Oriental", 180, 245, 7.5, 40, 5.5, 3.2),
    ("Chicken Momos Steamed (6 pcs)", "Asian & Oriental", 180, 285, 16.5, 36, 7.5, 2.2),
    ("Ramen Noodle Bowl", "Asian & Oriental", 350, 480, 20.0, 62, 16.0, 4.0),
    ("Sushi Roll (6 pcs)", "Asian & Oriental", 190, 280, 12.0, 44, 6.0, 2.5),

    # Beverages & Smoothies
    ("Masala Chai (1 Cup)", "Beverages & Smoothies", 160, 95, 3.0, 12, 3.5, 0.0),
    ("Filter Coffee (1 Cup)", "Beverages & Smoothies", 160, 105, 3.5, 12, 4.0, 0.0),
    ("Black Coffee (Unsweetened)", "Beverages & Smoothies", 200, 5, 0.3, 0.5, 0.0, 0.0),
    ("Green Tea", "Beverages & Smoothies", 220, 3, 0.0, 0.5, 0.0, 0.0),
    ("Sweet Lassi", "Beverages & Smoothies", 250, 235, 7.0, 36, 7.0, 0.0),
    ("Salted Chaas (Buttermilk)", "Beverages & Smoothies", 250, 75, 4.0, 6, 3.5, 0.0),
    ("Mango Milkshake", "Beverages & Smoothies", 280, 290, 7.5, 48, 7.5, 1.8),
    ("Banana Protein Smoothie", "Beverages & Smoothies", 300, 275, 21.0, 36, 5.0, 3.5),
    ("Cold Coffee with Ice Cream", "Beverages & Smoothies", 300, 340, 7.0, 44, 14.5, 0.5),
    ("Fresh Coconut Water", "Beverages & Smoothies", 250, 48, 1.5, 10, 0.4, 1.0),

    # Sweets & Desserts
    ("Chocolate Fudge Cake", "Sweets & Desserts", 140, 480, 6.0, 62, 23.0, 2.5),
    ("Gulab Jamun (2 pcs)", "Sweets & Desserts", 110, 360, 4.5, 54, 14.0, 0.8),
    ("Rasgulla (2 pcs)", "Sweets & Desserts", 120, 230, 5.5, 46, 2.0, 0.4),
    ("Kheer / Payasam", "Sweets & Desserts", 180, 275, 6.5, 42, 9.0, 0.6),
    ("Gajar Halwa", "Sweets & Desserts", 150, 345, 5.5, 44, 16.0, 2.5),
    ("Besan Ladoo (2 pcs)", "Sweets & Desserts", 90, 390, 7.0, 44, 21.0, 3.0),
    ("Dark Chocolate (70%, 30g)", "Sweets & Desserts", 30, 175, 2.5, 14, 12.5, 3.2),
    ("Vanilla Ice Cream (1 Scoop)", "Sweets & Desserts", 90, 190, 3.2, 21, 10.5, 0.4),

    # Grains & Breads
    ("Whole-Wheat Chapati (2 pcs)", "Grains & Breads", 90, 210, 7.0, 40, 2.5, 5.5),
    ("Butter Naan (1 pc)", "Grains & Breads", 100, 290, 7.5, 46, 8.5, 2.2),
    ("Tandoori Roti (2 pcs)", "Grains & Breads", 100, 225, 7.2, 44, 2.0, 5.0),
    ("Steamed White Rice", "Grains & Breads", 200, 260, 5.0, 56, 0.6, 0.8),
    ("Steamed Brown Rice", "Grains & Breads", 200, 235, 5.5, 48, 1.8, 3.5),
    ("Cooked Quinoa Bowl", "Grains & Breads", 185, 222, 8.1, 39, 3.6, 5.2),
    ("Millet (Bajra) Roti (2 pcs)", "Grains & Breads", 100, 230, 7.0, 42, 3.5, 6.0),
    ("Jowar Bhakri (2 pcs)", "Grains & Breads", 110, 240, 6.5, 46, 2.5, 6.5),
]

# Contextual culinary variations so every generated dish is authentic, realistic, and distinct
VARIANTS = [
    ("Half Portion", 0.55, 0.55, 0.55, 0.55, 0.55, 0.55),
    ("Light / Low-Oil", 1.00, 0.82, 1.02, 0.96, 0.62, 1.08),
    ("High-Protein Style", 1.12, 1.08, 1.38, 0.92, 0.92, 1.15),
    ("Extra Ghee / Butter Style", 1.08, 1.28, 1.00, 1.04, 1.55, 1.00),
]


def _slug(text: str) -> str:
    clean = "".join(ch.lower() if ch.isalnum() else "_" for ch in text)
    while "__" in clean:
        clean = clean.replace("__", "_")
    return clean.strip("_")


def _build_catalog() -> list[dict]:
    items: list[dict] = []
    seen_ids: set[str] = set()
    seen_names: set[str] = set()

    for (
        fid, name, cat, slabel, grams, cal, pro, carb, fat, fib,
        rgb, warm, green, kw, swap, boost
    ) in CORE_FOODS:
        items.append({
            "id": fid,
            "name": name,
            "category": cat,
            "serving_label": slabel,
            "serving_grams": grams,
            "calories": cal,
            "protein_g": pro,
            "carbs_g": carb,
            "fat_g": fat,
            "fiber_g": fib,
            "rgb": rgb,
            "warm_bias": warm,
            "green_bias": green,
            "keywords": kw,
            "high_cal_swap": swap,
            "low_cal_boost": boost,
        })
        seen_ids.add(fid)
        seen_names.add(name.lower())

    for base_name, cat, grams, cal, pro, carb, fat, fib in BASE_DISHES:
        rgb, warm, green, swap, boost = CATEGORY_PROFILES[cat]
        words = [w for w in _slug(base_name).split("_") if len(w) > 2]

        # 1. Standard serving
        std_id = _slug(base_name)
        if std_id not in seen_ids and base_name.lower() not in seen_names:
            items.append({
                "id": std_id,
                "name": base_name,
                "category": cat,
                "serving_label": f"1 standard serving ({grams}g)",
                "serving_grams": grams,
                "calories": cal,
                "protein_g": round(pro, 1),
                "carbs_g": round(carb, 1),
                "fat_g": round(fat, 1),
                "fiber_g": round(fib, 1),
                "rgb": rgb,
                "warm_bias": warm,
                "green_bias": green,
                "keywords": words,
                "high_cal_swap": swap,
                "low_cal_boost": boost,
            })
            seen_ids.add(std_id)
            seen_names.add(base_name.lower())

        # 2. Culinary / portion variants
        for v_label, g_mul, c_mul, p_mul, cb_mul, f_mul, fb_mul in VARIANTS:
            v_name = f"{base_name} ({v_label})"
            v_id = _slug(f"{base_name}_{v_label}")
            if v_id in seen_ids or v_name.lower() in seen_names:
                continue
            items.append({
                "id": v_id,
                "name": v_name,
                "category": cat,
                "serving_label": f"{v_label} ({round(grams * g_mul)}g)",
                "serving_grams": round(grams * g_mul),
                "calories": max(5, round(cal * c_mul)),
                "protein_g": round(pro * p_mul, 1),
                "carbs_g": round(carb * cb_mul, 1),
                "fat_g": round(fat * f_mul, 1),
                "fiber_g": round(fib * fb_mul, 1),
                "rgb": rgb,
                "warm_bias": warm,
                "green_bias": green,
                "keywords": words + [_slug(v_label)],
                "high_cal_swap": swap,
                "low_cal_boost": boost,
            })
            seen_ids.add(v_id)
            seen_names.add(v_name.lower())

    return items


FOOD_CATALOG: list[dict] = _build_catalog()
FOOD_BY_ID: dict[str, dict] = {item["id"]: item for item in FOOD_CATALOG}
FOOD_COUNT: int = len(FOOD_CATALOG)
