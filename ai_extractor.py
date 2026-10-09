"""
Gemini 3.8 Flash AI Extractor
Analyzes Government Job Notification details using Google Gemini 3.8 Flash API.
Includes:
- 3 Categories of Application Dates (Start, End, Correction/Fee)
- First Month In-Hand Salary calculation (Basic + DA + HRA - Deductions)
- 1-Sentence Simple Explanation (Bilingual)
- 3 Official Verified Links
"""
import urllib.request
import json
import logging
import sys
from typing import Dict, Any, Optional

# Ensure UTF-8 support for Kannada and Indian languages on Windows consoles
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from config import GEMINI_API_KEY, GEMINI_MODEL, GEMINI_API_ENDPOINT

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

EXTRACTION_SYSTEM_PROMPT = """
You are an expert Government Job Notification Analyzer specialized in Indian Central and State Government Exams (UPSC, SSC, KPSC, KEA, Banking, Railways).
Analyze the provided job notification title, source, and context, and extract accurate, structured details in Kannada and English.

Output must be in JSON format with the following keys:
{
  "job_title": "Official Exam/Job Title in English and Kannada",
  "one_sentence_explanation": "1 single clear sentence in simple Kannada explaining who can apply, the post name, and how the selection happens (1 ವಾಕ್ಯದ ನೇರ ಮತ್ತು ಸರಳ ವಿವರಣೆ)",
  "category": "Central Govt OR State Govt (Karnataka)",
  "total_posts": "Specific number of posts/vacancies or 'As per Notification'",
  "application_dates": {
    "start_date": "Online Application Opening Date & Time (ಅರ್ಜಿ ಪ್ರಾರಂಭ ದಿನಾಂಕ)",
    "end_date": "Last Date to Apply Online (ಅರ್ಜಿ ಸಲ್ಲಿಸಲು ಕೊನೆಯ ದಿನಾಂಕ)",
    "fee_or_correction_date": "Last date for Fee Payment or Application Correction Window (ಶುಲ್ಕ ಪಾವತಿ / ಅರ್ಜಿ ತಿದ್ದುಪಡಿ ದಿನಾಂಕ)"
  },
  "eligibility": "Educational qualification and Age Limit criteria (ವಿದ್ಯಾರ್ಹತೆ ಮತ್ತು ವಯೋಮಿತಿ)",
  "salary_range": "Official Pay Scale/Matrix Level as per Notification (ಉದಾ: ₹27,650 - ₹52,650)",
  "first_month_in_hand_salary": "Realistic estimated net take-home salary in first month (e.g. 'ಅಂದಾಜು ₹33,000 - ₹35,000/- (Basic + DA + HRA ಸೇರಿ)')",
  "testing_stages": ["Stage 1 (Written Exam/CBT)", "Stage 2 (Interview/Skill Test)", "Stage 3 (Document Verification)"],
  "skills_and_languages": "Required languages (e.g. Kannada compulsory test) and skills (e.g. Computer literacy, Typing)",
  "competition_percentage": "Estimated competition ratio based on historical exams (e.g. ~1:700 candidates per post) with disclaimer that live counters are not published during application window",
  "official_links": {
    "notification_pdf": "Direct link to Notification PDF",
    "apply_online": "Direct link to Application Portal or Official Portal",
    "official_website": "Main Department Home Website"
  }
}
"""

def extract_job_details_with_gemini_38(job_info: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """
    Invokes Gemini 3.8 Flash to analyze and structure the job alert.
    """
    prompt = f"""
Analyze this official recruitment notification:
- Source Organization: {job_info.get('source')}
- Category: {job_info.get('category')}
- Notification Title: {job_info.get('title')}
- Notification URL: {job_info.get('notification_url')}
- Portal URL: {job_info.get('portal_url')}

Generate a comprehensive, verified breakdown according to the requested JSON schema.
Pay special attention to:
1. 'one_sentence_explanation': exactly 1 crisp, highly informative sentence in Kannada.
2. 'application_dates': accurate 3 categories (Start, End, Fee/Correction).
3. 'first_month_in_hand_salary': calculate realistic take-home net salary (Basic + DA + HRA - NPS).
4. All 3 official links: Notification PDF, Apply Online Portal, Official Department Website.
"""

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": EXTRACTION_SYSTEM_PROMPT},
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.2,
            "responseMimeType": "application/json"
        }
    }

    url = f"{GEMINI_API_ENDPOINT}?key={GEMINI_API_KEY}"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"}
    )

    try:
        logging.info(f"Calling Gemini 3.8 Flash for: {job_info.get('title')[:50]}...")
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            candidate_text = result["candidates"][0]["content"]["parts"][0]["text"]
            structured_data = json.loads(candidate_text)
            return structured_data
    except Exception as e:
        logging.error(f"Gemini 3.8 Flash API Error: {e}")
        return None

if __name__ == "__main__":
    sample_job = {
        "source": "KPSC",
        "category": "State Govt (Karnataka)",
        "title": "Group C Non-Technical Various Posts Recruitment 2026",
        "notification_url": "https://kpsc.kar.nic.in/notification.pdf",
        "portal_url": "https://kpsc.kar.nic.in"
    }
    extracted = extract_job_details_with_gemini_38(sample_job)
    print("EXTRACTED RESULT VIA GEMINI 3.8 FLASH:")
    print(json.dumps(extracted, indent=2, ensure_ascii=False))
