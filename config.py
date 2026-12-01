"""Application configuration for CalorieLens AI (In Collaboration with Akash)."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
UPLOAD_DIR = DATA_DIR / "uploads"
SAMPLE_DIR = BASE_DIR / "static" / "samples"
DB_PATH = DATA_DIR / "calorielens.db"

APP_NAME = "CalorieLens AI"
APP_TAGLINE = "Food Recognition, Calorie Estimation & Smart Diet Guidance"
COLLABORATION_CREDIT = "In Collaboration with Akash"

SECRET_KEY = "calorielens-akash-mini-project-secret-key"
HOST = "127.0.0.1"
PORT = 5050

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "bmp"}
MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB
