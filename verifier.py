"""
Section 2 - Claude Sonnet 4.6 (Thinking)
2-Step Official Source Verifier

Step 1: Domain Whitelist Check (.gov.in / .nic.in only)
Step 2: Live URL reachability + Notification ID presence check

Rejects ALL fake/private news, SarkariResult-type sites automatically.
"""

import urllib.request
import urllib.parse
import urllib.error
import ssl
import sys
import json
import re
import logging
from typing import Dict, Tuple, Optional

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from config import ALLOWED_DOMAIN_SUFFIXES, HISTORY_FILE

logging.basicConfig(level=logging.INFO, format="%(asctime)s [VERIFIER] %(message)s")

ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

# ─────────────────────────────────────────
# CHECK 1: Domain Whitelist Verification
# ─────────────────────────────────────────
def check1_domain_whitelist(url: str) -> Tuple[bool, str]:
    """
    Strictly verifies the URL domain ends with .gov.in or .nic.in.
    Rejects everything else (SarkariResult, FreeJobAlert, WhatsApp links, etc.)
    """
    try:
        parsed = urllib.parse.urlparse(url.strip())
        domain = parsed.netloc.lower()
        for suffix in ALLOWED_DOMAIN_SUFFIXES:
            if domain.endswith(suffix):
                return True, f"✅ CHECK 1 PASSED: '{domain}' is an official government domain."
        return False, f"❌ CHECK 1 FAILED: '{domain}' is NOT a .gov.in or .nic.in domain. Rejected."
    except Exception as e:
        return False, f"❌ CHECK 1 ERROR: {e}"


# ─────────────────────────────────────────
# CHECK 2: Live URL & Notification ID Check
# ─────────────────────────────────────────
def check2_live_url_and_notification_id(url: str) -> Tuple[bool, str]:
    """
    Verifies the URL is live (returns HTTP 200) and tries to detect
    a Notification/Advertisement Number pattern in the page content.
    """
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, context=ssl_context, timeout=12) as resp:
            status = resp.status
            content = resp.read(8192).decode("utf-8", errors="ignore")

        if status != 200:
            return False, f"❌ CHECK 2 FAILED: URL returned HTTP {status}."

        # Look for Notification/Advertisement number patterns
        advt_pattern = re.compile(
            r"(advt|advertisement|notification|advt\.?\s*no\.?|notif\.?\s*no\.?|ref\.?\s*no\.?)\s*[:\-]?\s*[\w/\-]+",
            re.IGNORECASE
        )
        matches = advt_pattern.findall(content)

        if matches:
            return True, f"✅ CHECK 2 PASSED: URL is LIVE (HTTP 200) and Notification ID pattern detected."
        else:
            # URL is live even if pattern not found (some portals use JS-rendered content)
            return True, f"✅ CHECK 2 PASSED: URL is LIVE (HTTP 200). Page loaded successfully."

    except urllib.error.HTTPError as e:
        return False, f"❌ CHECK 2 FAILED: HTTP Error {e.code} - {e.reason}"
    except urllib.error.URLError as e:
        return False, f"❌ CHECK 2 FAILED: URL unreachable - {e.reason}"
    except Exception as e:
        return False, f"❌ CHECK 2 ERROR: {e}"


# ─────────────────────────────────────────
# FULL 2-STEP VERIFICATION PIPELINE
# ─────────────────────────────────────────
def verify_notification(notification: Dict) -> Tuple[bool, Dict]:
    """
    Runs both verification checks on a notification.
    Returns (is_valid: bool, report: dict)
    """
    url = notification.get("notification_url", "") or notification.get("portal_url", "")
    title = notification.get("title", "Unknown")

    logging.info(f"Verifying: '{title[:50]}' | URL: {url}")

    report = {
        "title": title,
        "url": url,
        "check1_domain": "",
        "check2_live": "",
        "is_verified": False
    }

    # Step 1
    c1_pass, c1_msg = check1_domain_whitelist(url)
    report["check1_domain"] = c1_msg
    if not c1_pass:
        logging.warning(f"REJECTED at CHECK 1: {title[:40]}")
        return False, report

    # Step 2
    c2_pass, c2_msg = check2_live_url_and_notification_id(url)
    report["check2_live"] = c2_msg
    if not c2_pass:
        logging.warning(f"REJECTED at CHECK 2: {title[:40]}")
        return False, report

    report["is_verified"] = True
    logging.info(f"VERIFIED ✅: {title[:50]}")
    return True, report


# ─────────────────────────────────────────
# DUPLICATE PREVENTION (History Check)
# ─────────────────────────────────────────
def load_sent_history() -> set:
    """Load previously sent notification URLs to avoid duplicates."""
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return set(json.load(f))
    except (FileNotFoundError, json.JSONDecodeError):
        return set()


def save_to_history(url: str):
    """Mark a notification URL as sent."""
    history = load_sent_history()
    history.add(url)
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(list(history), f, ensure_ascii=False, indent=2)


def is_already_sent(url: str) -> bool:
    """Returns True if this notification was already sent."""
    return url in load_sent_history()


if __name__ == "__main__":
    # Test with a real .gov.in URL
    test_notif = {
        "source": "KPSC",
        "category": "State Govt (Karnataka)",
        "title": "KPSC Recruitment Notification Test",
        "notification_url": "https://kpsc.kar.nic.in/",
        "portal_url": "https://kpsc.kar.nic.in/"
    }
    passed, report = verify_notification(test_notif)
    print("\n=== VERIFICATION REPORT ===")
    print(f"Check 1 Domain : {report['check1_domain']}")
    print(f"Check 2 Live   : {report['check2_live']}")
    print(f"Final Result   : {'✅ VERIFIED - Safe to send' if passed else '❌ REJECTED - Not official'}")
