"""Automated verification suite for CalorieLens AI (In Collaboration with Akash)."""

import io
import os
import tempfile
import unittest
from pathlib import Path

os.environ["CALORIELENS_NO_BROWSER"] = "1"

import config

# Use an isolated temporary database for testing so production data stays clean
_TEST_DB_DIR = tempfile.TemporaryDirectory()
config.DB_PATH = Path(_TEST_DB_DIR.name) / "test_calorielens.db"

from app import app
from bmi_suggestion_engine import generate_food_instructions
from database import has_any_users, init_db
from nutrition_db import FOOD_COUNT


class CalorieLensTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        app.config["TESTING"] = True
        cls.client = app.test_client()

    def _register_and_login(self, username="akash_new", password="secret123"):
        self.client.get("/logout")
        res = self.client.post(
            "/register",
            data={
                "full_name": "Akash Tester",
                "username": username,
                "email": f"{username}@example.com",
                "password": password,
                "confirm_password": password,
                "weight_kg": "68",
                "height_cm": "172",
                "age": "22",
                "gender": "male",
                "activity_level": "moderate",
                "goal": "maintain",
            },
            follow_redirects=True,
        )
        return res

    def test_01_clean_start_no_demo_account(self):
        self.assertFalse(has_any_users())
        demo_res = self.client.post("/demo-login")
        self.assertEqual(demo_res.status_code, 404)

        login_res = self.client.get("/login")
        self.assertEqual(login_res.status_code, 200)
        html = login_res.get_data(as_text=True)
        self.assertIn("In Collaboration with Akash", html)
        self.assertIn("Create Account", html)
        self.assertNotIn("Demo Login", html)

    def test_02_food_database_exceeds_500(self):
        self.assertGreaterEqual(FOOD_COUNT, 500)

    def test_03_register_logout_and_real_login(self):
        reg_res = self._register_and_login("student_akash", "pass1234")
        self.assertEqual(reg_res.status_code, 200)
        self.assertIn("Food Image Recognition", reg_res.get_data(as_text=True))

        self.client.get("/logout")
        login_res = self.client.post(
            "/login",
            data={"username": "student_akash", "password": "pass1234"},
            follow_redirects=True,
        )
        self.assertEqual(login_res.status_code, 200)
        self.assertIn("Akash Tester", login_res.get_data(as_text=True))

    def test_04_more_and_less_food_instructions(self):
        high = generate_food_instructions(
            food_calories=750,
            meal_type="Lunch",
            daily_target=2000,
            consumed_today=400,
            bmi_category="Overweight",
            goal="lose",
            food_id="paneer_butter_masala",
        )
        self.assertEqual(high["status"], "MORE")
        self.assertTrue(any("Portion Instruction" in line for line in high["instructions"]))

        low = generate_food_instructions(
            food_calories=145,
            meal_type="Lunch",
            daily_target=2200,
            consumed_today=300,
            bmi_category="Underweight",
            goal="gain",
            food_id="green_salad",
        )
        self.assertEqual(low["status"], "LESS")
        self.assertTrue(any("Calorie Booster" in line for line in low["instructions"]))

    def test_05_sample_upload_catalog_search_and_bmi(self):
        self._register_and_login("user_two", "pass5678")

        foods_res = self.client.get("/api/foods?q=biryani")
        self.assertEqual(foods_res.status_code, 200)
        foods_data = foods_res.get_json()
        self.assertGreaterEqual(foods_data["total_catalog"], 500)
        self.assertGreaterEqual(foods_data["count"], 1)

        res_sample = self.client.post(
            "/api/analyze-sample",
            json={"sample_id": "pizza", "portion": 1.5, "meal_type": "Lunch"},
        )
        self.assertEqual(res_sample.status_code, 200)
        data = res_sample.get_json()
        self.assertEqual(data["recognition"]["food_id"], "pizza")
        self.assertEqual(data["guidance"]["status"], "MORE")

        sample_bytes = (config.SAMPLE_DIR / "green_salad.png").read_bytes()
        res_upload = self.client.post(
            "/api/analyze",
            data={
                "image": (io.BytesIO(sample_bytes), "green_salad.png"),
                "portion": "1.0",
                "meal_type": "Lunch",
            },
            content_type="multipart/form-data",
        )
        self.assertEqual(res_upload.status_code, 200)
        up_data = res_upload.get_json()
        self.assertEqual(up_data["recognition"]["food_id"], "green_salad")
        self.assertEqual(up_data["guidance"]["status"], "LESS")

        bmi_res = self.client.post(
            "/api/bmi",
            json={
                "weight_kg": 68.0,
                "height_cm": 172.0,
                "age": 22,
                "gender": "male",
                "activity_level": "moderate",
                "goal": "maintain",
            },
        )
        self.assertEqual(bmi_res.status_code, 200)
        self.assertEqual(bmi_res.get_json()["profile"]["bmi"], 23.0)

        log_res = self.client.post(
            "/api/log-meal",
            json={
                "food_id": "oatmeal_bowl",
                "food_name": "Oatmeal & Berry Protein Bowl",
                "meal_type": "Breakfast",
                "portion_multiplier": 1.0,
                "calories": 295,
                "protein_g": 12.0,
                "carbs_g": 46.0,
                "fat_g": 7.0,
                "fiber_g": 7.5,
                "calorie_status": "BALANCED",
                "instruction_summary": "Balanced breakfast",
            },
        )
        self.assertEqual(log_res.status_code, 201)
        meal_id = log_res.get_json()["id"]

        ana_res = self.client.get("/api/analytics")
        self.assertEqual(ana_res.status_code, 200)
        self.assertEqual(len(ana_res.get_json()["weekly_series"]), 7)

        del_res = self.client.delete(f"/api/meals/{meal_id}")
        self.assertEqual(del_res.status_code, 200)


if __name__ == "__main__":
    unittest.main(verbosity=2)
