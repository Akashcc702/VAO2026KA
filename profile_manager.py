"""
User Profile Manager
Stores optional criteria for users in a JSON file.
Each criterion is 100% optional. If no profile exists, defaults to standard notification.
"""
import json
import os
from typing import Dict, Any, Optional

PROFILES_FILE = "user_profiles.json"

# The 10 Available Criteria (All Optional)
CRITERIA_KEYS = [
    "qualification",       # SSLC, PUC, Degree, BE/BTech, PG
    "age",                 # Integer (e.g. 24)
    "category",            # GM, 2A, 2B, 3A, 3B, SC, ST
    "govt_preference",     # State, Central, Both
    "sector_interest",     # Police, Administration, Banking, Teaching, Railways, Any
    "min_salary",          # e.g. 25000
    "kannada_medium",      # True / False
    "skills",              # e.g. "Computer Certificate, Typing"
    "exam_preference",     # "Written Only", "No Interview", "Physical Ok"
    "location_preference"  # "Karnataka Only", "All India"
]

def load_profiles() -> Dict[str, Dict[str, Any]]:
    if not os.path.exists(PROFILES_FILE):
        return {}
    try:
        with open(PROFILES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def save_profiles(profiles: Dict[str, Dict[str, Any]]):
    with open(PROFILES_FILE, "w", encoding="utf-8") as f:
        json.dump(profiles, f, ensure_ascii=False, indent=2)

def get_user_profile(chat_id: str) -> Optional[Dict[str, Any]]:
    profiles = load_profiles()
    return profiles.get(str(chat_id))

def set_user_profile(chat_id: str, criteria: Dict[str, Any]):
    profiles = load_profiles()
    # Filter only provided non-empty criteria
    clean_criteria = {k: v for k, v in criteria.items() if v is not None and v != ""}
    profiles[str(chat_id)] = clean_criteria
    save_profiles(profiles)

def clear_user_profile(chat_id: str):
    profiles = load_profiles()
    if str(chat_id) in profiles:
        del profiles[str(chat_id)]
        save_profiles(profiles)
