"""
Telegram Bot - Auto Pop-up Sender
Supports:
1. 🔵 Normal Notifications (If no criteria set)
2. 🟢 Green Notifications (If criteria MATCHES)
3. 🔴 Red Notifications (If criteria MISMATCHES with miss points comparison)
4. Inline Buttons: 3 Official Links + ⚙️ Edit Criteria Button
"""

import urllib.request
import urllib.parse
import json
import sys
import logging
from typing import Dict, Any, Optional, List

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
from profile_manager import get_user_profile
from matching_engine import match_job_with_profile

logging.basicConfig(level=logging.INFO, format="%(asctime)s [BOT] %(message)s")

TELEGRAM_API_BASE = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"


def _call_telegram_api(endpoint: str, payload: Dict) -> Dict:
    url = f"{TELEGRAM_API_BASE}/{endpoint}"
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json; charset=utf-8"}
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        logging.error(f"Telegram API call failed [{endpoint}]: {e}")
        return {"ok": False, "error": str(e)}


def format_job_alert(job: Dict[str, Any], match_status: str, matched_points: List[str], miss_points: List[str]) -> str:
    """
    Builds the message based on match status:
    - GREEN (MATCH)
    - RED (MISMATCH)
    - BLUE (NORMAL)
    """
    title       = job.get("job_title", "Govt Job Notification")
    one_line    = job.get("one_sentence_explanation", "")
    category    = job.get("category", "Government of India")
    posts       = job.get("total_posts", "As per Notification")
    
    dates = job.get("application_dates", {})
    start_date      = dates.get("start_date", "ಅಧಿಸೂಚನೆಯಂತೆ")
    end_date        = dates.get("end_date", "ಅಧಿಸೂಚನೆಯಂತೆ")
    fee_corr_date   = dates.get("fee_or_correction_date", "ಅಧಿಸೂಚನೆಯಂತೆ")

    eligibility = job.get("eligibility", "As per Notification PDF")
    pay_scale   = job.get("salary_range", "As per Pay Commission")
    in_hand     = job.get("first_month_in_hand_salary", "ಅಂದಾಜು ಲೆಕ್ಕಾಚಾರ ಲಭ್ಯವಿಲ್ಲ")
    stages      = job.get("testing_stages", [])
    skills      = job.get("skills_and_languages", "As per Notification")
    competition = job.get("competition_percentage", "Historical data not available")

    stages_text = "\n".join([f"  {i+1}️⃣ {s}" for i, s in enumerate(stages)]) if stages else "  1️⃣ Written Exam\n  2️⃣ Document Verification"

    # 1. Header Banner based on Match Status
    if match_status == "MATCH":
        header_banner = """🟢🟢🟢🟢🟢🟢🟢🟢🟢🟢🟢🟢🟢🟢
✅ *ನಿಮ್ಮ ಪ್ರೊಫೈಲ್‌ಗೆ ಹೊಂದಿಕೆಯಾಗುತ್ತದೆ / 100% ELIGIBLE*
🟢🟢🟢🟢🟢🟢🟢🟢🟢🟢🟢🟢🟢🟢"""
        comparison_block = "\n🎯 *ನಿಮ್ಮ ಮ್ಯಾಚಿಂಗ್ ವರದಿ (Criteria Match):*\n" + "\n".join([f" • {m}" for m in matched_points]) + "\n"
    elif match_status == "MISMATCH":
        header_banner = """🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴
❌ *ನಿಮ್ಮ ಪ್ರೊಫೈಲ್‌ಗೆ ಹೊಂದಿಕೆಯಾಗುತ್ತಿಲ್ಲ / NOT ELIGIBLE*
🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴🔴"""
        comparison_block = "\n🔍 *ಹೊಂದಿಕೆಯಾಗದ ಅಂಶಗಳು (Miss Points):*\n" + "\n".join([f" • {m}" for m in miss_points])
        if matched_points:
            comparison_block += "\n\n✅ *ಹೊಂದಿಕೆಯಾದ ಅಂಶಗಳು:*\n" + "\n".join([f" • {m}" for m in matched_points])
        comparison_block += "\n"
    else:
        # NORMAL (Blue/Neutral)
        header_banner = """🔵🔵🔵🔵🔵🔵🔵🔵🔵🔵🔵🔵🔵🔵
📢 *ಸಾಮಾನ್ಯ ಉದ್ಯೋಗ ಅಧಿಸೂಚನೆ / GENERAL ALERT*
🔵🔵🔵🔵🔵🔵🔵🔵🔵🔵🔵🔵🔵🔵"""
        comparison_block = ""

    one_line_block = f"\n💡 *ಸಾರಾಂಶ (1-Line Summary):*\n_{one_line}_\n" if one_line else ""

    message = f"""{header_banner}

🔰 *{title}*
{one_line_block}{comparison_block}━━━━━━━━━━━━━━━━━━━━━
🗓 *ಪ್ರಮುಖ ದಿನಾಂಕಗಳು (3 Categories):*
• 🟢 ಅರ್ಜಿ ಪ್ರಾರಂಭ: *{start_date}*
• 🔴 ಅರ್ಜಿ ಸಲ್ಲಿಕೆಗೆ ಕೊನೆಯ ದಿನಾಂಕ: *{end_date}*
• 🟡 ಶುಲ್ಕ ಪಾವತಿ / ತಿದ್ದುಪಡಿ ದಿನಾಂಕ: *{fee_corr_date}*

🏛 *ವರ್ಗ / Category:* {category}
👥 *ಒಟ್ಟು ಹುದ್ದೆಗಳು / Vacancies:* {posts}
💰 *ವೇತನ ಶ್ರೇಣಿ (Pay Scale):* {pay_scale}
💵 *ಮೊದಲ ತಿಂಗಳು ಕೈಗೆ ಸಿಗುವ ಸಂಬಳ (In-Hand):*
👉 *{in_hand}*

🎓 *ಅರ್ಹತೆ / Eligibility:*
{eligibility}

🗣 *ಭಾಷೆ & ಕೌಶಲ್ಯ / Language & Skills:*
{skills}

📝 *ಆಯ್ಕೆ ಹಂತಗಳು / Testing Stages:*
{stages_text}

📊 *ಸ್ಪರ್ಧಾ ವಿಶ್ಲೇಷಣೆ / Competition:*
{competition}

━━━━━━━━━━━━━━━━━━━━━
✅ *ಅಧಿಕೃತ ಮೂಲ (2-Step Verified .gov.in)*
🔗 ಕೆಳಗಿನ ಬಟನ್‌ಗಳನ್ನು ಬಳಸಿ ↓"""

    return message


def build_inline_buttons(links: Dict[str, str]) -> Dict:
    """
    3 Official Verified Links + 1 Change Criteria Button.
    """
    notification_pdf  = links.get("notification_pdf", "https://kpsc.kar.nic.in")
    apply_online      = links.get("apply_online", "https://kpsc.kar.nic.in")
    official_website  = links.get("official_website", "https://kpsc.kar.nic.in")

    return {
        "inline_keyboard": [
            [
                {"text": "📄 1. Notification PDF", "url": notification_pdf}
            ],
            [
                {"text": "📝 2. Apply Online", "url": apply_online}
            ],
            [
                {"text": "🌐 3. Official Website", "url": official_website}
            ],
            [
                {"text": "⚙️ ಪ್ರೊಫೈಲ್ / Criteria ಬದಲಾಯಿಸಿ (Optional)", "callback_data": "edit_criteria"}
            ]
        ]
    }


def send_job_alert(job: Dict[str, Any], links: Dict[str, str], target_chat_id: str = TELEGRAM_CHAT_ID) -> bool:
    """
    Matches against user profile and sends customized alert.
    """
    profile = get_user_profile(target_chat_id)
    status, matched, missed = match_job_with_profile(job, profile)

    message  = format_job_alert(job, status, matched, missed)
    keyboard = build_inline_buttons(links)

    payload = {
        "chat_id":    target_chat_id,
        "text":       message,
        "parse_mode": "Markdown",
        "reply_markup": keyboard,
        "disable_web_page_preview": False
    }

    result = _call_telegram_api("sendMessage", payload)
    if result.get("ok"):
        logging.info(f"✅ Alert sent [{status}]! message_id={result.get('result', {}).get('message_id')}")
        return True
    else:
        logging.error(f"❌ Failed to send alert: {result}")
        return False


if __name__ == "__main__":
    # Test all 3 states (Normal, Green, Red) to show live proof in user's Telegram!
    from profile_manager import set_user_profile, clear_user_profile

    sample_job = {
        "job_title": "KPSC Assistant Engineer (Civil) Recruitment 2026",
        "one_sentence_explanation": "ಬಿ.ಇ ಸಿವಿಲ್ ಇಂಜಿನಿಯರಿಂಗ್ ಪದವೀಧರರಿಗೆ ಲಿಖಿತ ಪರೀಕ್ಷೆಯ ಮೂಲಕ ಲೋಕೋಪಯೋಗಿ ಇಲಾಖೆಯಲ್ಲಿ ನೇಮಕ ಮಾಡುವ ರಾಜ್ಯ ಸರ್ಕಾರಿ ಉದ್ಯೋಗ.",
        "category": "State Govt (Karnataka)",
        "total_posts": "350 Posts",
        "application_dates": {
            "start_date": "15-Oct-2026",
            "end_date": "15-Nov-2026",
            "fee_or_correction_date": "18-Nov-2026"
        },
        "eligibility": "B.E in Civil Engineering | ವಯೋಮಿತಿ: 18 - 35 ವರ್ಷ",
        "salary_range": "₹43,100 – ₹83,900 (Level 7)",
        "first_month_in_hand_salary": "ಅಂದಾಜು ₹52,000/- ರಿಂದ ₹56,000/- (Basic + DA + HRA ಸೇರಿ)",
        "testing_stages": [
            "Stage 1: ಕಡ್ಡಾಯ ಕನ್ನಡ ಭಾಷಾ ಪರೀಕ್ಷೆ",
            "Stage 2: ಸ್ಪರ್ಧಾತ್ಮಕ ಪರೀಕ್ಷೆ (Technical Paper 1 & General Paper 2)",
            "Stage 3: ದಾಖಲಾತಿ ಪರಿಶೀಲನೆ"
        ],
        "skills_and_languages": "ಕನ್ನಡ ಭಾಷಾ ಜ್ಞಾನ ಕಡ್ಡಾಯ | ಸಿವಿಲ್ ಇಂಜಿನಿಯರಿಂಗ್ ತಾಂತ್ರಿಕ ಜ್ಞಾನ",
        "competition_percentage": "ಹಿಂದಿನ ವರ್ಷದ ಅಂದಾಜು: 1 ಹುದ್ದೆಗೆ ~180 ಅಭ್ಯರ್ಥಿಗಳು"
    }

    sample_links = {
        "notification_pdf": "https://kpsc.kar.nic.in/",
        "apply_online":     "https://kpsc.kar.nic.in/",
        "official_website": "https://kpsc.kar.nic.in/"
    }

    print("--- 1. Testing NORMAL (No criteria set) ---")
    clear_user_profile(TELEGRAM_CHAT_ID)
    send_job_alert(sample_job, sample_links)

    print("--- 2. Testing RED MISMATCH (User with B.Com applied for Civil Engg) ---")
    set_user_profile(TELEGRAM_CHAT_ID, {
        "qualification": "B.Com / Any Degree",
        "age": 24,
        "govt_preference": "State"
    })
    send_job_alert(sample_job, sample_links)

    print("--- 3. Testing GREEN MATCH (Matching Civil Engg profile) ---")
    set_user_profile(TELEGRAM_CHAT_ID, {
        "qualification": "B.E in Civil",
        "age": 24,
        "govt_preference": "State"
    })
    send_job_alert(sample_job, sample_links)
