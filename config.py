import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    GEMINI_MODEL = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.7-flash"
    )

    MAX_INPUT_LENGTH = int(
        os.getenv("MAX_INPUT_LENGTH", "10000")
    )

    DEBUG = os.getenv("DEBUG", "False").lower() == "true"