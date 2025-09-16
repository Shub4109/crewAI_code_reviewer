import os
from dotenv import load_dotenv

# Load .env file
load_dotenv()

class Settings:
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

settings = Settings()
