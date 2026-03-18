import csv
import logging
from pathlib import Path
from datetime import datetime

import scrapy
from scrapy.http import Response
from job_scraper.items import JobItem

logger = logging.getLogger(__name__)


class JobDetailSpider(scrapy.Spider):
    name = "job_detail"

    custom_settings = {
        "DOWNLOAD_DELAY": 2,
        "CONCURRENT_REQUESTS": 2,
    }

    def __init__(self, links_file=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        candidates = [
            Path(__file__).parents[3] / "data" / "raw" / "job_links.csv",
            Path(__file__).parents[4] / "data" / "raw" / "job_links.csv",
            Path("../data/raw/job_links.csv"),
            Path("../../data/raw/job_links.csv"),
        ]
        if links_file:
            self.links_file = Path(links_file)
        else:
            self.links_file = next((p for p in candidates if p.exists()), candidates[0])

    def start_requests(self):
        logger.info(f"Reading links from: {self.links_file.resolve()}")
        if not self.links_file.exists():
            logger.error(f"Links file not found: {self.links_file.resolve()}")
            return

        count = 0
        with open(self.links_file, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                url = row.get("url", "").strip()
                if not url:
                    continue
                yield scrapy.Request(
                    url=url,
                    callback=self._parse_job,
                    errback=self._handle_error,
                    meta={
                        "company": row.get("company", ""),
                        "source_type": row.get("source_type", ""),
                        "title_hint": row.get("title", ""),
                    },
                    dont_filter=True,
                )
                count += 1
        logger.info(f"Queued {count} job URLs")

    def _parse_job(self, response: Response):
        item = JobItem()
        item["job_url"]      = response.url
        item["source_type"]  = response.meta.get("source_type", "greenhouse")
        item["scraped_at"]   = datetime.utcnow().isoformat()
        item["company_name"] = response.meta.get("company", "")

        item["job_title"] = (
            response.css("h1.app-title::text").get("")
            or response.css("h1::text").get("")
            or response.meta.get("title_hint", "")
        ).strip()

        item["location"] = (
            response.css(".location::text").get("")
            or response.css("[class*='location']::text").get("")
            or ""
        ).strip()

        item["department"] = (
            response.css(".department::text").get("")
            or response.css("[class*='department']::text").get("")
            or "N/A"
        ).strip()

        item["employment_type"] = "full-time"
        item["posted_date"]     = ""

        desc = ""
        for sel in ["#content", ".content", "[class*='description']", "main", "article", "section"]:
            parts = response.css(f"{sel} *::text").getall()
            text = " ".join(p.strip() for p in parts if p.strip())
            if len(text) > len(desc):
                desc = text
        item["job_description"]  = desc[:3000]
        item["required_skills"]  = []
        item["experience_level"] = ""
        item["salary_range"]     = ""

        yield item

    def _handle_error(self, failure):
        logger.warning(f"Failed: {failure.request.url}")
