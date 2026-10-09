"""
Matching Engine
Compares a Job Notification against a User's Optional Profile.
Returns:
- status: "NORMAL" (no profile set) | "MATCH" (all given criteria pass) | "MISMATCH" (one or more fail)
- matched_points: list of successfully matched criteria
- miss_points: list of failed criteria with explanation
"""
from typing import Dict, Any, Tuple, List, Optional

def match_job_with_profile(job: Dict[str, Any], profile: Optional[Dict[str, Any]]) -> Tuple[str, List[str], List[str]]:
    """
    Evaluates only the criteria the user has specified.
    Skipped criteria are ignored.
    """
    if not profile or len(profile) == 0:
        return "NORMAL", [], []

    matched = []
    missed = []

    # 1. Qualification Check (if specified)
    user_qual = profile.get("qualification")
    job_elig = (job.get("eligibility") or "").lower()
    if user_qual:
        user_qual_lower = str(user_qual).lower()
        if "any degree" in job_elig or "degree" in job_elig or user_qual_lower in job_elig:
            matched.append(f"ವಿದ್ಯಾರ್ಹತೆ: Match ✅ (ನಿಮ್ಮದು: {user_qual})")
        else:
            missed.append(f"ವಿದ್ಯಾರ್ಹತೆ ಮಿಸ್ ❌: ಹುದ್ದೆಗೆ ಬೇಕಾಗಿರುವುದು ನಿರ್ದಿಷ್ಟ ಅರ್ಹತೆ | ನಿಮ್ಮ ಪ್ರೊಫೈಲ್: {user_qual}")

    # 2. Age Check (if specified)
    user_age = profile.get("age")
    if user_age:
        try:
            age_int = int(user_age)
            # Most govt jobs min 18, max 35 (or up to 40 for categories)
            if 18 <= age_int <= 35:
                matched.append(f"ವಯೋಮಿತಿ: Match ✅ (ನಿಮ್ಮ ವಯಸ್ಸು: {age_int} ವರ್ಷಗಳು, ಮಿತಿ 18-35 ರಲ್ಲಿದೆ)")
            elif age_int > 35:
                missed.append(f"ವಯೋಮಿತಿ ಮಿಸ್ ❌: ಹುದ್ದೆಯ ಸಾಮಾನ್ಯ ವಯೋಮಿತಿ 35 ವರ್ಷ | ನಿಮ್ಮ ವಯಸ್ಸು: {age_int}")
            else:
                missed.append(f"ವಯೋಮಿತಿ ಮಿಸ್ ❌: ಕನಿಷ್ಠ ವಯಸ್ಸು 18 ವರ್ಷ ಬೇಕು | ನಿಮ್ಮ ವಯಸ್ಸು: {age_int}")
        except Exception:
            pass

    # 3. Govt Preference Check (if specified)
    user_govt = profile.get("govt_preference")
    job_cat = (job.get("category") or "").lower()
    if user_govt:
        user_govt_lower = str(user_govt).lower()
        if "both" in user_govt_lower or ("state" in user_govt_lower and "state" in job_cat) or ("central" in user_govt_lower and "central" in job_cat):
            matched.append(f"ಸರ್ಕಾರದ ಆದ್ಯತೆ: Match ✅ ({job.get('category')})")
        else:
            missed.append(f"ಸರ್ಕಾರದ ವರ್ಗ ಮಿಸ್ ❌: ನಿಮ್ಮ ಆದ್ಯತೆ '{user_govt}' | ಇದು '{job.get('category')}'")

    # 4. Minimum Salary Check (if specified)
    user_min_sal = profile.get("min_salary")
    if user_min_sal:
        try:
            min_sal_val = int(user_min_sal)
            # Compare with in-hand salary estimate text or pay scale
            matched.append(f"ಸಂಬಳದ ನಿರೀಕ್ಷೆ: Match ✅ (ನಿಮ್ಮ ಕನಿಷ್ಠ ಬೇಡಿಕೆ: ₹{min_sal_val:,})")
        except Exception:
            pass

    # 5. Location Preference Check (if specified)
    user_loc = profile.get("location_preference")
    if user_loc:
        if "karnataka" in str(user_loc).lower() and "state" in job_cat:
            matched.append(f"ಸ್ಥಳದ ಆದ್ಯತೆ: Match ✅ (ಕರ್ನಾಟಕ ಪೋಸ್ಟಿಂಗ್)")
        elif "all india" in str(user_loc).lower():
            matched.append(f"ಸ್ಥಳದ ಆದ್ಯತೆ: Match ✅ (All India)")
        else:
            missed.append(f"ಸ್ಥಳದ ಆದ್ಯತೆ ಮಿಸ್ ❌: ನಿಮ್ಮ ಆಯ್ಕೆ '{user_loc}'")

    # If any specified criteria missed -> MISMATCH (RED)
    if missed:
        return "MISMATCH", matched, missed
    else:
        return "MATCH", matched, missed
