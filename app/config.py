import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

PATIENTS_FILE = Path(
    os.getenv("PATIENTS_FILE", str(PROJECT_ROOT / "data" / "patients.json"))
)
MODEL_PATH = Path(
    os.getenv(
        "MODEL_PATH",
        str(PROJECT_ROOT / "artifacts" / "insurance_premium_model.pkl"),
    )
)
MODEL_VERSION = os.getenv("MODEL_VERSION", "1.0.0")
