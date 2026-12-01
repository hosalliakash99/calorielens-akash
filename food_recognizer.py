"""Image-based Food Recognition & Calorie Estimation engine using Pillow + NumPy."""

import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageStat

from nutrition_db import FOOD_CATALOG


def _extract_visual_features(image_path: str | Path) -> dict:
    """Extract center-weighted color, green/warm dominance, brightness, and texture features."""
    with Image.open(image_path) as img:
        rgb_img = img.convert("RGB").resize((160, 160))
        arr = np.asarray(rgb_img, dtype=np.float32)

    # Focus on center 65% where the food plate usually sits
    center = arr[28:132, 28:132]
    r = center[:, :, 0]
    g = center[:, :, 1]
    b = center[:, :, 2]

    # Exclude nearly pure white plate edges when calculating food colors
    non_plate_mask = ~((r > 228) & (g > 228) & (b > 228))
    if np.sum(non_plate_mask) > 200:
        r_vals = r[non_plate_mask]
        g_vals = g[non_plate_mask]
        b_vals = b[non_plate_mask]
    else:
        r_vals, g_vals, b_vals = r.flatten(), g.flatten(), b.flatten()

    mean_r = float(np.mean(r_vals))
    mean_g = float(np.mean(g_vals))
    mean_b = float(np.mean(b_vals))

    # Green dominance & warm (red/orange/golden) dominance
    green_dom = float(np.mean((g_vals > r_vals + 10) & (g_vals > b_vals + 10)))
    warm_dom = float(np.mean((r_vals > b_vals + 22) & (r_vals >= g_vals - 15)))
    brightness = float(np.mean((r_vals + g_vals + b_vals) / 3.0))

    # Edge/texture richness using simple gradient magnitude
    gray = 0.299 * center[:, :, 0] + 0.587 * center[:, :, 1] + 0.114 * center[:, :, 2]
    gx = np.abs(np.diff(gray, axis=1))
    gy = np.abs(np.diff(gray, axis=0))
    texture = float((np.mean(gx) + np.mean(gy)) / 2.0)

    stat = ImageStat.Stat(rgb_img)
    return {
        "mean_rgb": (round(mean_r, 1), round(mean_g, 1), round(mean_b, 1)),
        "green_dom": round(green_dom, 3),
        "warm_dom": round(warm_dom, 3),
        "brightness": round(brightness, 1),
        "texture": round(texture, 2),
        "stddev": round(float(sum(stat.stddev) / 3.0), 2),
    }


def recognize_food(
    image_path: str | Path,
    portion_multiplier: float = 1.0,
    food_hint: str = "",
) -> dict:
    """
    Predict food item from an uploaded image, estimate calories & macros,
    and return top 3 candidates with confidence scores.
    """
    portion_multiplier = max(0.25, min(3.0, float(portion_multiplier or 1.0)))
    features = _extract_visual_features(image_path)
    filename_stem = Path(image_path).stem.lower().replace("-", "_").replace(" ", "_")
    hint_clean = (food_hint or "").strip().lower()

    scored = []
    mean_r, mean_g, mean_b = features["mean_rgb"]

    for item in FOOD_CATALOG:
        tr, tg, tb = item["rgb"]
        rgb_dist = math.sqrt((mean_r - tr) ** 2 + (mean_g - tg) ** 2 + (mean_b - tb) ** 2)
        color_score = max(0.0, 1.0 - (rgb_dist / 260.0))

        warm_diff = abs(features["warm_dom"] - item["warm_bias"])
        green_diff = abs(features["green_dom"] - item["green_bias"])
        bias_score = max(0.0, 1.0 - (0.55 * warm_diff + 0.75 * green_diff))

        keyword_boost = 0.0
        if item["id"] == filename_stem or (hint_clean and item["id"] == hint_clean):
            keyword_boost += 1.25
        for kw in item["keywords"]:
            if kw in filename_stem:
                keyword_boost += 0.35
            if hint_clean and kw in hint_clean:
                keyword_boost += 0.55

        raw_score = (0.48 * color_score) + (0.37 * bias_score) + min(keyword_boost, 1.35)
        scored.append((raw_score, item))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    top_three_raw = scored[:3]

    # Softmax normalization for clean confidence percentages
    scores_only = [s for s, _ in top_three_raw]
    max_s = max(scores_only)
    exps = [math.exp((s - max_s) * 4.5) for s in scores_only]
    exp_sum = sum(exps) or 1.0

    candidates = []
    for idx, (raw_s, item) in enumerate(top_three_raw):
        conf = round((exps[idx] / exp_sum) * 100.0, 1)
        candidates.append({
            "id": item["id"],
            "name": item["name"],
            "category": item["category"],
            "confidence": conf,
            "calories": round(item["calories"] * portion_multiplier),
        })

    best = top_three_raw[0][1]
    estimated_calories = round(best["calories"] * portion_multiplier)

    return {
        "food_id": best["id"],
        "food_name": best["name"],
        "category": best["category"],
        "serving_label": best["serving_label"],
        "serving_grams": round(best["serving_grams"] * portion_multiplier),
        "portion_multiplier": portion_multiplier,
        "confidence": candidates[0]["confidence"],
        "calories": estimated_calories,
        "protein_g": round(best["protein_g"] * portion_multiplier, 1),
        "carbs_g": round(best["carbs_g"] * portion_multiplier, 1),
        "fat_g": round(best["fat_g"] * portion_multiplier, 1),
        "fiber_g": round(best["fiber_g"] * portion_multiplier, 1),
        "high_cal_swap": best["high_cal_swap"],
        "low_cal_boost": best["low_cal_boost"],
        "candidates": candidates,
        "visual_features": features,
    }
