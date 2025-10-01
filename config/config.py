import os
from dotenv import load_dotenv

load_dotenv()

SLACK_BOT_TOKEN = os.getenv("SLACK_BOT_TOKEN")
SLACK_SIGNING_SECRET = os.getenv("SLACK_SIGNING_SECRET")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PORT = int(os.getenv("PORT", 8000))

TIME_RANGES = {
    "hourly": 1,
    "daily": 24,
    "weekly": 168,
    "monthly": 720
}

COMMAND_MAPPINGS = {
    "/summarize": "daily",
    "/summarize-n": "custom_days",
    "/summarize-channel": "target_channel"
}

# OpenAI Configuration
OPENAI_MODEL = "gpt-4o"
OPENAI_MAX_TOKENS = 1500
OPENAI_TEMPERATURE = 0.7 