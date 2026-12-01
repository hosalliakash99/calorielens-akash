"""Main Flask web server for CalorieLens AI (In Collaboration with Akash)."""

import csv
import io
import os
import threading
import uuid
import webbrowser
from functools import wraps

from flask import (
    Flask,
    Response,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.utils import secure_filename

import config
from bmi_suggestion_engine import calculate_bmi_profile, generate_food_instructions
from database import (
    authenticate_user,
    create_user,
    delete_meal_log,
    get_analytics_payload,
    get_today_calories,
    get_user_by_id,
    get_user_meals,
    has_any_users,
    init_db,
    save_meal_log,
    update_user_bmi,
)
from food_recognizer import recognize_food
from nutrition_db import FOOD_BY_ID, FOOD_CATALOG, FOOD_COUNT

app = Flask(__name__)
app.config["SECRET_KEY"] = config.SECRET_KEY
app.config["MAX_CONTENT_LENGTH"] = config.MAX_CONTENT_LENGTH

init_db()


def _allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in config.ALLOWED_EXTENSIONS


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            if request.path.startswith("/api/"):
                return jsonify({"error": "Authentication required"}), 401
            return redirect(url_for("login"))
        return fn(*args, **kwargs)

    return wrapper


def _current_user() -> dict | None:
    uid = session.get("user_id")
    return get_user_by_id(uid) if uid else None


@app.context_processor
def inject_brand():
    return {
        "app_name": config.APP_NAME,
        "app_tagline": config.APP_TAGLINE,
        "collaboration_credit": config.COLLABORATION_CREDIT,
    }


@app.route("/login", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        user = authenticate_user(username, password)
        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        flash("Invalid username/email or password. Please check your credentials or create an account.", "error")

    return render_template("login.html", mode="login", has_users=has_any_users())


@app.route("/register", methods=["GET", "POST"])
def register():
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "")
        full_name = request.form.get("full_name", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        try:
            weight_kg = float(request.form.get("weight_kg", 68.0) or 68.0)
            height_cm = float(request.form.get("height_cm", 172.0) or 172.0)
            age = int(request.form.get("age", 22) or 22)
        except ValueError:
            flash("Please enter valid numeric values for weight, height, and age.", "error")
            return render_template("login.html", mode="register", has_users=has_any_users())

        gender = request.form.get("gender", "male")
        activity_level = request.form.get("activity_level", "moderate")
        goal = request.form.get("goal", "maintain")

        ok, msg = create_user(
            username=username,
            full_name=full_name,
            email=email,
            password=password,
            confirm_password=confirm_password,
            weight_kg=weight_kg,
            height_cm=height_cm,
            age=age,
            gender=gender,
            activity_level=activity_level,
            goal=goal,
        )
        if ok:
            user = authenticate_user(username, password)
            if user:
                session["user_id"] = user["id"]
                session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        flash(msg, "error")

    return render_template("login.html", mode="register", has_users=has_any_users())


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
@login_required
def dashboard():
    user = _current_user()
    if not user:
        session.clear()
        return redirect(url_for("login"))

    bmi_profile = calculate_bmi_profile(
        user["weight_kg"],
        user["height_cm"],
        user["age"],
        user["gender"],
        user["activity_level"],
        user["goal"],
    )
    today_calories = get_today_calories(user["id"])
    samples = [
        {"id": "pizza", "label": "Pizza", "file": "pizza.png"},
        {"id": "green_salad", "label": "Green Salad", "file": "green_salad.png"},
        {"id": "masala_dosa", "label": "Masala Dosa", "file": "masala_dosa.png"},
        {"id": "chicken_biryani", "label": "Biryani", "file": "chicken_biryani.png"},
        {"id": "oatmeal_bowl", "label": "Oatmeal Bowl", "file": "oatmeal_bowl.png"},
    ]
    return render_template(
        "dashboard.html",
        user=user,
        bmi_profile=bmi_profile,
        today_calories=today_calories,
        samples=samples,
        catalog=FOOD_CATALOG,
        food_count=FOOD_COUNT,
    )


def _build_analysis_response(user: dict, recognition: dict, meal_type: str, image_url: str = "") -> dict:
    bmi_profile = calculate_bmi_profile(
        user["weight_kg"],
        user["height_cm"],
        user["age"],
        user["gender"],
        user["activity_level"],
        user["goal"],
    )
    consumed_today = get_today_calories(user["id"])
    guidance = generate_food_instructions(
        food_calories=recognition["calories"],
        meal_type=meal_type,
        daily_target=user["daily_calorie_target"],
        consumed_today=consumed_today,
        bmi_category=bmi_profile["bmi_category"],
        goal=user["goal"],
        food_id=recognition["food_id"],
        custom_swap=recognition.get("high_cal_swap", ""),
        custom_boost=recognition.get("low_cal_boost", ""),
    )
    return {
        "recognition": recognition,
        "guidance": guidance,
        "meal_type": meal_type,
        "image_url": image_url,
        "consumed_today": consumed_today,
        "daily_target": user["daily_calorie_target"],
    }


@app.route("/api/analyze", methods=["POST"])
@login_required
def api_analyze():
    user = _current_user()
    if "image" not in request.files:
        return jsonify({"error": "Please upload a food image."}), 400

    file = request.files["image"]
    if not file or file.filename == "":
        return jsonify({"error": "No image selected."}), 400
    if not _allowed_file(file.filename):
        return jsonify({"error": "Unsupported file type. Use PNG, JPG, JPEG, or WEBP."}), 400

    portion = float(request.form.get("portion", 1.0) or 1.0)
    meal_type = request.form.get("meal_type", "Lunch")
    food_hint = request.form.get("food_hint", "")

    config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_name = secure_filename(file.filename)
    unique_name = f"{uuid.uuid4().hex[:8]}_{safe_name}"
    save_path = config.UPLOAD_DIR / unique_name
    file.save(save_path)

    recognition = recognize_food(save_path, portion_multiplier=portion, food_hint=food_hint)
    payload = _build_analysis_response(user, recognition, meal_type, image_url="")
    return jsonify(payload)


@app.route("/api/analyze-sample", methods=["POST"])
@login_required
def api_analyze_sample():
    user = _current_user()
    data = request.get_json(silent=True) or {}
    sample_id = data.get("sample_id", "pizza")
    portion = float(data.get("portion", 1.0) or 1.0)
    meal_type = data.get("meal_type", "Lunch")

    sample_file = config.SAMPLE_DIR / f"{sample_id}.png"
    if not sample_file.exists():
        return jsonify({"error": "Sample food image not found."}), 404

    recognition = recognize_food(sample_file, portion_multiplier=portion, food_hint=sample_id)
    payload = _build_analysis_response(
        user, recognition, meal_type, image_url=url_for("static", filename=f"samples/{sample_id}.png")
    )
    return jsonify(payload)


@app.route("/api/foods", methods=["GET"])
@login_required
def api_foods():
    q = (request.args.get("q", "") or "").strip().lower()
    category = (request.args.get("category", "") or "").strip()
    results = []
    for item in FOOD_CATALOG:
        if category and item["category"] != category:
            continue
        if q and q not in item["name"].lower() and q not in item["category"].lower():
            continue
        results.append({
            "id": item["id"],
            "name": item["name"],
            "category": item["category"],
            "calories": item["calories"],
        })
    return jsonify({"total_catalog": FOOD_COUNT, "count": len(results), "foods": results[:80]})


@app.route("/api/analyze-catalog", methods=["POST"])
@login_required
def api_analyze_catalog():
    user = _current_user()
    data = request.get_json(silent=True) or {}
    food_id = data.get("food_id", "")
    portion = max(0.25, min(3.0, float(data.get("portion", 1.0) or 1.0)))
    meal_type = data.get("meal_type", "Lunch")

    item = FOOD_BY_ID.get(food_id)
    if not item:
        return jsonify({"error": "Selected food item not found."}), 404

    recognition = {
        "food_id": item["id"],
        "food_name": item["name"],
        "category": item["category"],
        "serving_label": item["serving_label"],
        "serving_grams": round(item["serving_grams"] * portion),
        "portion_multiplier": portion,
        "confidence": 100.0,
        "calories": round(item["calories"] * portion),
        "protein_g": round(item["protein_g"] * portion, 1),
        "carbs_g": round(item["carbs_g"] * portion, 1),
        "fat_g": round(item["fat_g"] * portion, 1),
        "fiber_g": round(item["fiber_g"] * portion, 1),
        "high_cal_swap": item["high_cal_swap"],
        "low_cal_boost": item["low_cal_boost"],
        "candidates": [
            {
                "id": item["id"],
                "name": item["name"],
                "category": item["category"],
                "confidence": 100.0,
                "calories": round(item["calories"] * portion),
            }
        ],
    }
    payload = _build_analysis_response(user, recognition, meal_type)
    return jsonify(payload)


@app.route("/api/log-meal", methods=["POST"])
@login_required
def api_log_meal():
    user = _current_user()
    data = request.get_json(silent=True) or {}
    if not data.get("food_name") or data.get("calories") is None:
        return jsonify({"error": "food_name and calories are required."}), 400

    meal_id = save_meal_log(user["id"], data)
    return jsonify({"id": meal_id, "message": "Meal logged successfully."}), 201


@app.route("/api/meals", methods=["GET"])
@login_required
def api_meals():
    user = _current_user()
    meals = get_user_meals(user["id"], limit=40)
    return jsonify({"meals": meals, "today_calories": get_today_calories(user["id"])})


@app.route("/api/meals/<int:meal_id>", methods=["DELETE"])
@login_required
def api_delete_meal(meal_id: int):
    user = _current_user()
    ok = delete_meal_log(user["id"], meal_id)
    if not ok:
        return jsonify({"error": "Meal not found."}), 404
    return jsonify({"message": "Meal removed."})


@app.route("/api/bmi", methods=["GET", "POST"])
@login_required
def api_bmi():
    user = _current_user()
    if request.method == "POST":
        data = request.get_json(silent=True) or {}
        profile = calculate_bmi_profile(
            weight_kg=data.get("weight_kg", user["weight_kg"]),
            height_cm=data.get("height_cm", user["height_cm"]),
            age=data.get("age", user["age"]),
            gender=data.get("gender", user["gender"]),
            activity_level=data.get("activity_level", user["activity_level"]),
            goal=data.get("goal", user["goal"]),
        )
        update_user_bmi(user["id"], profile)
        return jsonify({"profile": profile, "message": "BMI & daily target updated!"})

    profile = calculate_bmi_profile(
        user["weight_kg"],
        user["height_cm"],
        user["age"],
        user["gender"],
        user["activity_level"],
        user["goal"],
    )
    return jsonify({"profile": profile})


@app.route("/api/analytics", methods=["GET"])
@login_required
def api_analytics():
    user = _current_user()
    return jsonify(get_analytics_payload(user["id"]))


@app.route("/api/export-csv", methods=["GET"])
@login_required
def api_export_csv():
    user = _current_user()
    meals = get_user_meals(user["id"], limit=100)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        ["Date", "Meal Type", "Food Name", "Portion", "Calories", "Protein (g)", "Carbs (g)", "Fat (g)", "Status"]
    )
    for m in meals:
        writer.writerow([
            m["logged_date"],
            m["meal_type"],
            m["food_name"],
            m["portion_multiplier"],
            m["calories"],
            m["protein_g"],
            m["carbs_g"],
            m["fat_g"],
            m["calorie_status"],
        ])
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename=calorielens_{user['username']}_report.csv"},
    )


def open_browser_once(url: str) -> None:
    if os.environ.get("CALORIELENS_NO_BROWSER") != "1":
        threading.Timer(1.1, lambda: webbrowser.open_new(url)).start()


if __name__ == "__main__":
    app_url = f"http://{config.HOST}:{config.PORT}/"
    print("=" * 64)
    print(f"  {config.APP_NAME}  |  {config.COLLABORATION_CREDIT}")
    print(f"  Opening directly in browser: {app_url}")
    print("=" * 64)
    open_browser_once(app_url)
    app.run(host=config.HOST, port=config.PORT, debug=False, use_reloader=False)
