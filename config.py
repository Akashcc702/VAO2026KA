"""
Configuration File for Telegram Govt Job Bot
Contains environment-loaded credentials and official portal URLs.
Tokens are loaded securely from Environment Variables (GitHub Secrets / Local .env).
"""
import os

# Telegram Bot Credentials (loaded securely from environment)
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "7681529222")

# Google Gemini API Settings (loaded securely from environment)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# Strictly configured for Gemini 3.8 Flash model
GEMINI_MODEL = "gemini-3.8-flash"
GEMINI_API_ENDPOINT = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"

# Official Government Portals (Strict Whitelist: only .gov.in and .nic.in)
OFFICIAL_SOURCES = [
    {
        "name": "Karnataka Public Service Commission (KPSC)",
        "type": "State Govt (Karnataka)",
        "url": "https://kpsc.kar.nic.in/",
        "domain": "kpsc.kar.nic.in"
    },
    {
        "name": "Karnataka Examination Authority (KEA)",
        "type": "State Govt (Karnataka)",
        "url": "https://cetonline.karnataka.gov.in/kea/",
        "domain": "cetonline.karnataka.gov.in"
    },
    {
        "name": "Staff Selection Commission (SSC)",
        "type": "Central Govt",
        "url": "https://ssc.gov.in/",
        "domain": "ssc.gov.in"
    },
    {
        "name": "Union Public Service Commission (UPSC)",
        "type": "Central Govt",
        "url": "https://upsc.gov.in/examinations/active-exams",
        "domain": "upsc.gov.in"
    }
]

# Strict Whitelist Endings for Double Verification
ALLOWED_DOMAIN_SUFFIXES = [".gov.in", ".nic.in"]

# Database / Storage of sent notifications to prevent duplicates
HISTORY_FILE = "sent_jobs_history.json"
