"""
Cloud Runner for GitHub Actions
Designed to run headless in the cloud on a 4-hour cron schedule.
Scrapes official portals, verifies authenticity, extracts via Gemini 3.8 Flash,
and delivers instant pop-ups to the user's Telegram.
Zero PC dependency.
"""

import sys
import logging
from datetime import datetime

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from scraper import scrape_all_official_portals
from verifier import verify_notification, is_already_sent, save_to_history
from ai_extractor import extract_job_details_with_gemini_38
from bot import send_job_alert, send_system_message

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [CLOUD_RUNNER] %(message)s"
)

def run_cloud_cycle():
    now_str = datetime.now().strftime("%d %b %Y %I:%M %p")
    logging.info(f"🚀 Cloud Cycle triggered at {now_str} UTC/IST")

    notifications = scrape_all_official_portals()
    logging.info(f"Total raw notifications fetched: {len(notifications)}")

    sent_count = 0

    for notif in notifications:
        url = notif.get("notification_url") or notif.get("portal_url", "")

        # Skip if already sent in past cycles
        if is_already_sent(url):
            logging.info(f"⏩ Already notified: {notif.get('title', '')[:40]}")
            continue

        # Step 1 & 2 Verification
        is_valid, report = verify_notification(notif)
        if not is_valid:
            logging.warning(f"❌ Failed verification: {notif.get('title', '')[:40]}")
            continue

        # Extract details with Gemini 3.8 Flash
        logging.info(f"🧠 Analyzing with Gemini 3.8 Flash: {notif.get('title', '')[:40]}")
        job_details = extract_job_details_with_gemini_38(notif)
        if not job_details:
            logging.warning("⚠️ AI extraction failed or empty, skipping.")
            continue

        links = job_details.get("official_links", {})
        if not links:
            links = {
                "notification_pdf": url,
                "apply_online": notif.get("portal_url", url),
                "official_website": notif.get("portal_url", url)
            }

        # Deliver instant pop-up to Telegram
        success = send_job_alert(job_details, links)
        if success:
            save_to_history(url)
            sent_count += 1
            logging.info(f"✅ Delivered to Telegram: {notif.get('title', '')[:40]}")

    logging.info(f"🏁 Cloud Cycle finished. New alerts delivered: {sent_count}")
    return sent_count

if __name__ == "__main__":
    run_cloud_cycle()
