
import os
from pathlib import Path
from dotenv import load_dotenv

# Find the main project folder
BASE_DIR = Path(__file__).resolve().parent

# Load environment settings
load_dotenv(BASE_DIR / ".env")


class Settings:
    PROJECT_NAME = "SAMADHANX"

    PROJECT_TAGLINE = "Every Voice. A Better Resolution."

    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "samadhanx-local-demo-secret-change-before-deployment"
    )

    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{BASE_DIR / 'samadhanx.db'}"
    )

    DEBUG = os.getenv("DEBUG", "True").lower() == "true"

    ALLOWED_HOSTS = os.getenv(
        "ALLOWED_HOSTS",
        "127.0.0.1,localhost"
    ).split(",")

    DEFAULT_LANGUAGE = "en"

    SUPPORTED_LANGUAGES = [
        "English",
        "Telugu",
        "Hindi",
        "Tamil",
        "Kannada",
        "Malayalam"
    ]

    UPLOAD_DIR = BASE_DIR / "uploads"

    MAX_UPLOAD_SIZE = 5 * 1024 * 1024

    ALLOWED_FILE_TYPES = [
        ".jpg",
        ".jpeg",
        ".png",
        ".pdf"
    ]


settings = Settings()

# Create upload directory if it does not exist
settings.UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)
