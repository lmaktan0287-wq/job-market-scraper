"""
Selenium Job Link Collector (Fixed)
=====================================
Collects job detail page URLs from public Greenhouse-hosted job boards.

Key fixes vs original:
- Greenhouse migrated from boards.greenhouse.io -> job-boards.greenhouse.io
- Job links are now in <table> rows: td a[href*='/jobs/']
- Pagination handled by clicking Next button
- Replaced Lever/Ashby (bot-blocking) with more Greenhouse boards

Usage:
    python selenium/job_link_collector.py
    python selenium/job_link_collector.py --role "Data Analyst" --no-headless
"""

import csv
import time
import argparse
import logging
from pathlib import Path
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    NoSuchElementException,
)
from webdriver_manager.chrome import ChromeDriverManager

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

OUTPUT_PATH = Path(__file__).parent.parent / "data" / "raw" / "job_links.csv"
REQUEST_DELAY = 3.0
PAGE_LOAD_TIMEOUT = 20

JOB_SOURCES = [
    {"name": "Anthropic",  "url": "https://job-boards.greenhouse.io/anthropic",  "type": "greenhouse"},
    {"name": "Stripe",     "url": "https://job-boards.greenhouse.io/stripe",     "type": "greenhouse"},
    {"name": "Figma",      "url": "https://job-boards.greenhouse.io/figma",      "type": "greenhouse"},
    {"name": "HubSpot",    "url": "https://job-boards.greenhouse.io/hubspot",    "type": "greenhouse"},
    {"name": "Duolingo",   "url": "https://job-boards.greenhouse.io/duolingo",   "type": "greenhouse"},
]


def build_driver(headless=True):
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1400,900")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36"
    )
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=options)
    driver.set_page_load_timeout(PAGE_LOAD_TIMEOUT)
    return driver


def collect_greenhouse(driver, source, role_filter):
    links = []
    company = source["name"]
    base_url = source["url"]
    wait = WebDriverWait(driver, PAGE_LOAD_TIMEOUT)
    url = f"{base_url}?q={role_filter.replace(' ', '+')}" if role_filter else base_url
    page = 1

    while True:
        logger.info(f"[Greenhouse] {company} - page {page}: {url}")
        try:
            driver.get(url)
        except TimeoutException:
            driver.execute_script("window.stop();")

        try:
            wait.until(EC.presence_of_element_located(
                (By.CSS_SELECTOR, "table tbody tr, a[href*='/jobs/']")
            ))
        except TimeoutException:
            logger.warning(f"[Greenhouse] Timed out at {company} page {page}")
            break

        time.sleep(REQUEST_DELAY)

        job_anchors = driver.find_elements(
            By.CSS_SELECTOR, "table tbody tr td a, a[href*='/jobs/']"
        )

        page_count = 0
        seen_on_page = set()
        for anchor in job_anchors:
            href = anchor.get_attribute("href") or ""
            title = anchor.text.strip()
            if "/jobs/" not in href or href in seen_on_page:
                continue
            if not title:
                title = href.split("/")[-1].replace("-", " ").title()
            seen_on_page.add(href)
            links.append({
                "company": company,
                "title": title,
                "url": href,
                "source_type": "greenhouse",
                "collected_at": datetime.utcnow().isoformat(),
            })
            page_count += 1

        logger.info(f"[Greenhouse] {company} page {page}: {page_count} jobs found")

        try:
            next_btn = driver.find_element(
                By.XPATH,
                "//a[contains(@aria-label,'Next') or contains(text(),'Next')]"
                "[not(@disabled) and not(contains(@class,'disabled'))]"
            )
            next_url = next_btn.get_attribute("href")
            if next_url and next_url != url:
                url = next_url
                page += 1
                time.sleep(REQUEST_DELAY)
            else:
                break
        except NoSuchElementException:
            break

        if page > 10:
            break

    logger.info(f"[Greenhouse] {company}: {len(links)} total jobs")
    return links


def collect_all(role_filter="", headless=True):
    all_links = []
    driver = build_driver(headless=headless)
    try:
        for source in JOB_SOURCES:
            try:
                links = collect_greenhouse(driver, source, role_filter)
                all_links.extend(links)
            except Exception as e:
                logger.error(f"Error scraping {source['name']}: {e}")
            time.sleep(REQUEST_DELAY)
    finally:
        driver.quit()

    seen_urls = set()
    unique = []
    for link in all_links:
        if link["url"] not in seen_urls:
            seen_urls.add(link["url"])
            unique.append(link)

    logger.info(f"Total unique job links collected: {len(unique)}")
    return unique


def save_links(links, output_path=OUTPUT_PATH):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["company", "title", "url", "source_type", "collected_at"]
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(links)
    logger.info(f"Saved {len(links)} links to {output_path}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--role", default="")
    parser.add_argument("--no-headless", action="store_true")
    parser.add_argument("--output", default=str(OUTPUT_PATH))
    args = parser.parse_args()
    links = collect_all(role_filter=args.role, headless=not args.no_headless)
    save_links(links, Path(args.output))


if __name__ == "__main__":
    main()
