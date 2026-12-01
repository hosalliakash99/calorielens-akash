"""SQLite persistence layer for CalorieLens AI (In Collaboration with Akash)."""

import sqlite3
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash

import config
from bmi_suggestion_engine import calculate_bmi_profile


def get_connection() -> sqlite3.Connection:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    config.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create database schema cleanly with no pre-seeded demo account."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            weight_kg REAL DEFAULT 68.0,
            height_cm REAL DEFAULT 172.0,
            age INTEGER DEFAULT 22,
            gender TEXT DEFAULT 'male',
            activity_level TEXT DEFAULT 'moderate',
            goal TEXT DEFAULT 'maintain',
            daily_calorie_target INTEGER DEFAULT 2200,
            created_at TEXT NOT NULL
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS meal_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            food_id TEXT,
            food_name TEXT NOT NULL,
            meal_type TEXT NOT NULL,
            portion_multiplier REAL DEFAULT 1.0,
            calories INTEGER NOT NULL,
            protein_g REAL DEFAULT 0,
            carbs_g REAL DEFAULT 0,
            fat_g REAL DEFAULT 0,
            fiber_g REAL DEFAULT 0,
            calorie_status TEXT NOT NULL,
            instruction_summary TEXT,
            image_path TEXT,
            logged_date TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS bmi_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            weight_kg REAL NOT NULL,
            height_cm REAL NOT NULL,
            bmi REAL NOT NULL,
            category TEXT NOT NULL,
            daily_target INTEGER NOT NULL,
            recorded_date TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        """
    )

    conn.commit()
    conn.close()


def has_any_users() -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) AS cnt FROM users")
    count = int(cur.fetchone()["cnt"])
    conn.close()
    return count > 0


def create_user(
    username: str,
    full_name: str,
    email: str,
    password: str,
    confirm_password: str = "",
    weight_kg: float = 68.0,
    height_cm: float = 172.0,
    age: int = 22,
    gender: str = "male",
    activity_level: str = "moderate",
    goal: str = "maintain",
) -> tuple[bool, str]:
    username_clean = (username or "").strip().lower()
    full_name_clean = (full_name or "").strip()
    email_clean = (email or "").strip().lower()

    if len(full_name_clean) < 2:
        return False, "Please enter your full name (at least 2 characters)."
    if len(username_clean) < 3 or " " in username_clean:
        return False, "Username must be at least 3 characters with no spaces."
    if "@" not in email_clean or "." not in email_clean:
        return False, "Please enter a valid email address."
    if len(password or "") < 6:
        return False, "Password must be at least 6 characters long."
    if confirm_password and password != confirm_password:
        return False, "Passwords do not match. Please re-enter carefully."

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE username = ? OR email = ?", (username_clean, email_clean))
    existing = cur.fetchone()
    if existing:
        conn.close()
        return False, "An account with this username or email already exists."

    profile = calculate_bmi_profile(
        weight_kg=weight_kg,
        height_cm=height_cm,
        age=age,
        gender=gender,
        activity_level=activity_level,
        goal=goal,
    )
    now_str = datetime.now().isoformat(timespec="seconds")
    today_str = datetime.now().date().isoformat()

    cur.execute(
        """
        INSERT INTO users (
            username, full_name, email, password_hash,
            weight_kg, height_cm, age, gender, activity_level, goal,
            daily_calorie_target, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            username_clean,
            full_name_clean,
            email_clean,
            generate_password_hash(password),
            profile["weight_kg"],
            profile["height_cm"],
            profile["age"],
            profile["gender"],
            profile["activity_level"],
            profile["goal"],
            profile["daily_calorie_target"],
            now_str,
        ),
    )
    user_id = cur.lastrowid

    cur.execute(
        """
        INSERT INTO bmi_history (user_id, weight_kg, height_cm, bmi, category, daily_target, recorded_date, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            profile["weight_kg"],
            profile["height_cm"],
            profile["bmi"],
            profile["bmi_category"],
            profile["daily_calorie_target"],
            today_str,
            now_str,
        ),
    )
    conn.commit()
    conn.close()
    return True, "Account created successfully! Welcome to CalorieLens AI."


def authenticate_user(username_or_email: str, password: str) -> dict | None:
    ident = (username_or_email or "").strip().lower()
    if not ident or not password:
        return None
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE username = ? OR email = ?", (ident, ident))
    row = cur.fetchone()
    conn.close()
    if row and check_password_hash(row["password_hash"], password):
        return dict(row)
    return None


def get_user_by_id(user_id: int) -> dict | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE id = ?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def get_today_calories(user_id: int) -> int:
    today_str = datetime.now().date().isoformat()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT COALESCE(SUM(calories), 0) AS total FROM meal_logs WHERE user_id = ? AND logged_date = ?",
        (user_id, today_str),
    )
    total = cur.fetchone()["total"]
    conn.close()
    return int(total)


def save_meal_log(user_id: int, meal: dict) -> int:
    now = datetime.now()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO meal_logs (
            user_id, food_id, food_name, meal_type, portion_multiplier,
            calories, protein_g, carbs_g, fat_g, fiber_g,
            calorie_status, instruction_summary, image_path, logged_date, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            meal.get("food_id", ""),
            meal["food_name"],
            meal.get("meal_type", "Lunch"),
            float(meal.get("portion_multiplier", 1.0)),
            int(meal["calories"]),
            float(meal.get("protein_g", 0)),
            float(meal.get("carbs_g", 0)),
            float(meal.get("fat_g", 0)),
            float(meal.get("fiber_g", 0)),
            meal.get("calorie_status", "BALANCED"),
            meal.get("instruction_summary", ""),
            meal.get("image_path", ""),
            meal.get("logged_date") or now.date().isoformat(),
            now.isoformat(timespec="seconds"),
        ),
    )
    meal_id = cur.lastrowid
    conn.commit()
    conn.close()
    return int(meal_id)


def get_user_meals(user_id: int, limit: int = 30) -> list[dict]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT * FROM meal_logs
        WHERE user_id = ?
        ORDER BY logged_date DESC, id DESC
        LIMIT ?
        """,
        (user_id, limit),
    )
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def delete_meal_log(user_id: int, meal_id: int) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM meal_logs WHERE id = ? AND user_id = ?", (meal_id, user_id))
    deleted = cur.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


def update_user_bmi(user_id: int, profile: dict) -> None:
    now = datetime.now()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        UPDATE users
        SET weight_kg = ?, height_cm = ?, age = ?, gender = ?,
            activity_level = ?, goal = ?, daily_calorie_target = ?
        WHERE id = ?
        """,
        (
            profile["weight_kg"],
            profile["height_cm"],
            profile["age"],
            profile["gender"],
            profile["activity_level"],
            profile["goal"],
            profile["daily_calorie_target"],
            user_id,
        ),
    )
    cur.execute(
        """
        INSERT INTO bmi_history (user_id, weight_kg, height_cm, bmi, category, daily_target, recorded_date, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            profile["weight_kg"],
            profile["height_cm"],
            profile["bmi"],
            profile["bmi_category"],
            profile["daily_calorie_target"],
            now.date().isoformat(),
            now.isoformat(timespec="seconds"),
        ),
    )
    conn.commit()
    conn.close()


def get_analytics_payload(user_id: int) -> dict:
    user = get_user_by_id(user_id)
    target = user["daily_calorie_target"] if user else 2200
    today = datetime.now().date()
    today_str = today.isoformat()

    conn = get_connection()
    cur = conn.cursor()

    days = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        d_str = d.isoformat()
        cur.execute(
            "SELECT COALESCE(SUM(calories), 0) AS cal FROM meal_logs WHERE user_id = ? AND logged_date = ?",
            (user_id, d_str),
        )
        cal = int(cur.fetchone()["cal"])
        days.append({
            "date": d_str,
            "label": d.strftime("%a"),
            "calories": cal,
            "target": target,
        })

    cur.execute(
        """
        SELECT
            COALESCE(SUM(calories), 0) AS calories,
            COALESCE(SUM(protein_g), 0) AS protein,
            COALESCE(SUM(carbs_g), 0) AS carbs,
            COALESCE(SUM(fat_g), 0) AS fat,
            COALESCE(SUM(fiber_g), 0) AS fiber
        FROM meal_logs
        WHERE user_id = ? AND logged_date = ?
        """,
        (user_id, today_str),
    )
    today_macros = dict(cur.fetchone())

    week_start = (today - timedelta(days=6)).isoformat()
    cur.execute(
        """
        SELECT meal_type, COALESCE(SUM(calories), 0) AS calories
        FROM meal_logs
        WHERE user_id = ? AND logged_date >= ?
        GROUP BY meal_type
        """,
        (user_id, week_start),
    )
    meal_breakdown = {row["meal_type"]: int(row["calories"]) for row in cur.fetchall()}

    cur.execute(
        """
        SELECT recorded_date, bmi, weight_kg, category
        FROM bmi_history
        WHERE user_id = ?
        ORDER BY id DESC
        LIMIT 10
        """,
        (user_id,),
    )
    bmi_trend = list(reversed([dict(r) for r in cur.fetchall()]))

    conn.close()
    return {
        "daily_target": target,
        "today_macros": {k: round(float(v), 1) for k, v in today_macros.items()},
        "weekly_series": days,
        "meal_breakdown": meal_breakdown,
        "bmi_trend": bmi_trend,
    }
