import os
from pathlib import Path
from dotenv import load_dotenv

# Locate the .env file in the FastAPI project folder
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# Overdue fine settings
OVERDUE_FINE_RATE = float(os.getenv("OVERDUE_FINE_RATE", "5.00"))
OVERDUE_FINE_GRACE_DAYS = int(os.getenv("OVERDUE_FINE_GRACE_DAYS", "0"))