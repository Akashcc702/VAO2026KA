"""
Official Government Portal Scraper
Fetches active notifications from official .gov.in and .nic.in portals.
"""
import urllib.request
import urllib.parse
from bs4 import BeautifulSoup
import re
import ssl
import sys
from typing import List, Dict
import logging

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from config import OFFICIAL_SOURCES

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# Bypass SSL verify issues if any government site has intermediate certificate chains
ssl_context = ssl.create_default_context()
ssl_context.check_hostname = False
ssl_context.verify_mode = ssl.CERT_NONE

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9,kn;q=0.8"
}

def fetch_html(url: str) -> str:
    """Fetch raw HTML content from an official portal."""
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, context=ssl_context, timeout=15) as response:
            return response.read().decode("utf-8", errors="ignore")
    except Exception as e:
        logging.warning(f"Failed to fetch {url}: {e}")
        return ""

def scrape_kpsc() -> List[Dict]:
    """Scrape latest notifications from Karnataka PSC."""
    notifications = []
    url = "https://kpsc.kar.nic.in/"
    html = fetch_html(url)
    if not html:
        return notifications

    soup = BeautifulSoup(html, "html.parser")
    # Find links related to recruitment, notification, or results
    for a in soup.find_all("a", href=True):
        text = a.get_text(strip=True)
        href = a["href"]
        if any(keyword in text.lower() for keyword in ["notification", "recruitment", "ಅಧಿಸೂಚನೆ", "ಹುದ್ದೆ", "application", "group"]):
            full_url = urllib.parse.urljoin(url, href)
            notifications.append({
                "source": "KPSC",
                "category": "State Govt (Karnataka)",
                "title": text or "KPSC Recruitment Notification",
                "notification_url": full_url,
                "portal_url": url
            })
    return notifications[:5]

def scrape_kea() -> List[Dict]:
    """Scrape latest notifications from Karnataka Examination Authority (KEA)."""
    notifications = []
    url = "https://cetonline.karnataka.gov.in/kea/"
    html = fetch_html(url)
    if not html:
        return notifications

    soup = BeautifulSoup(html, "html.parser")
    for a in soup.find_all("a", href=True):
        text = a.get_text(strip=True)
        href = a["href"]
        if any(k in text.lower() for keyword in ["recruitment", "ನೇಮಕಾತಿ", "application", "ಅರ್ಜಿ", "notification"] for k in [keyword]):
            full_url = urllib.parse.urljoin(url, href)
            notifications.append({
                "source": "KEA",
                "category": "State Govt (Karnataka)",
                "title": text,
                "notification_url": full_url,
                "portal_url": url
            })
    return notifications[:5]

def scrape_upsc() -> List[Dict]:
    """Scrape active examinations from UPSC."""
    notifications = []
    url = "https://upsc.gov.in/examinations/active-exams"
    html = fetch_html(url)
    if not html:
        return notifications

    soup = BeautifulSoup(html, "html.parser")
    # UPSC table rows
    for row in soup.find_all("tr"):
        cols = row.find_all("td")
        if len(cols) >= 2:
            title_col = cols[0]
            link = title_col.find("a")
            if link and link.get("href"):
                title = link.get_text(strip=True)
                pdf_url = urllib.parse.urljoin("https://upsc.gov.in", link["href"])
                notifications.append({
                    "source": "UPSC",
                    "category": "Central Govt",
                    "title": title,
                    "notification_url": pdf_url,
                    "portal_url": "https://upsc.gov.in"
                })
    return notifications[:5]

def scrape_all_official_portals() -> List[Dict]:
    """Scrapes all official sources and aggregates notifications."""
    all_notifs = []
    logging.info("Scraping KPSC...")
    all_notifs.extend(scrape_kpsc())
    
    logging.info("Scraping KEA...")
    all_notifs.extend(scrape_kea())
    
    logging.info("Scraping UPSC...")
    all_notifs.extend(scrape_upsc())
    
    logging.info(f"Total extracted notifications: {len(all_notifs)}")
    return all_notifs

if __name__ == "__main__":
    results = scrape_all_official_portals()
    for idx, item in enumerate(results, 1):
        print(f"[{idx}] {item['source']} ({item['category']}): {item['title'][:60]} -> {item['notification_url']}")
