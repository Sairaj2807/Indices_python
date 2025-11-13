# newsbot/scraper.py
import json
import logging
import os
from datetime import datetime
import pytz
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from .config import FOREXFACTORY_NEWS_URL, NEWS_FILE, FOREXFACTORY_BASE

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

def _make_driver(headless=True):
    options = Options()
    if headless:
        # use new headless flag for modern Chrome
        options.add_argument("--headless=new")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--log-level=3")
    options.add_argument("user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36")
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    return driver

def _absolute_url(href: str) -> str:
    """Convert relative forex factory path to absolute URL if needed."""
    if not href:
        return ""
    if href.startswith("http://") or href.startswith("https://"):
        return href
    # sometimes href like '/news/12345-foo/hit' or just 'news/123'
    if href.startswith("/"):
        return FOREXFACTORY_BASE + href
    return FOREXFACTORY_BASE + "/" + href.lstrip("/")

def fetch_forex_news(limit: int = 20, headless: bool = True) -> list:
    """
    Scrape medium/high impact news from ForexFactory and save to NEWS_FILE.
    Returns list of items: {title, source_text, source_url}
    """
    driver = None
    news_list = []
    try:
        driver = _make_driver(headless=headless)
        logger.info("Loading ForexFactory news page...")
        driver.get(FOREXFACTORY_NEWS_URL)

        try:
            WebDriverWait(driver, 20).until(
                EC.presence_of_all_elements_located((By.CSS_SELECTOR, "li.flexposts__story"))
            )
        except Exception:
            logger.warning("Timed out waiting for stories - will parse page source fallback.")

        html = driver.page_source
        soup = BeautifulSoup(html, "lxml")
        stories = soup.select("li.flexposts__story")

        now = datetime.now(pytz.timezone("Asia/Kolkata"))
        curr_date = now.strftime("%d-%m-%Y")
        curr_time = now.strftime("%H:%M:%S")

        count = 0
        for story in stories:
            if count >= limit:
                break
            try:
                classes = story.get("class", [])
                class_str = " ".join(classes) if isinstance(classes, list) else str(classes)
                # accept medium or high
                if ("flexposts__story--medium" not in class_str) and ("flexposts__story--high" not in class_str):
                    continue

                title_elem = story.select_one(".flexposts__story-title a")
                if not title_elem:
                    continue
                title = title_elem.get_text(strip=True)

                source_elem = story.select_one(".flexposts__caption a")
                source_text = ""
                source_href = ""
                if source_elem:
                    source_text = source_elem.get("data-source") or source_elem.get_text(strip=True) or ""
                    source_href = source_elem.get("href") or ""
                # Some stories have only the story link; if source_href empty, try story link
                if not source_href:
                    # sometimes title link points to a forexfactory internal page that still contains external source inside
                    story_link = title_elem.get("href", "")
                    source_href = story_link or ""

                source_url = _absolute_url(source_href)

                item = {
                    "title": title,
                    "source_text": source_text or "ForexFactory",
                    "source_url": source_url
                }
                news_list.append(item)
                count += 1
            except Exception as e:
                logger.exception("Skipping story due to error: %s", e)

        payload = {
            "scraped_on_date": curr_date,
            "scraped_on_time": curr_time,
            "total_news": len(news_list),
            "news": news_list
        }

        # ensure directory exists
        dirname = os.path.dirname(NEWS_FILE)
        if dirname and not os.path.exists(dirname):
            os.makedirs(dirname, exist_ok=True)

        with open(NEWS_FILE, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=4)

        logger.info("Scraped %d news items.", len(news_list))
        return news_list

    except Exception as e:
        logger.exception("Fatal scrape error: %s", e)
        return []
    finally:
        if driver:
            driver.quit()
