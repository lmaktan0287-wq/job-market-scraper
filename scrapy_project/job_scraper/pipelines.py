"""
Scrapy Pipelines
=================
Three sequential pipelines:

1. DeduplicationPipeline  — drops records with duplicate job_url
2. NormalizationPipeline  — cleans and normalises field values
3. ExportPipeline         — writes final CSV and JSON to data/final/
"""

import csv
import json
import re
import logging
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)

# Common skill keywords to extract from job descriptions
SKILL_KEYWORDS = [
    # Languages
    "python", "r", "sql", "java", "scala", "javascript", "typescript",
    "c++", "c#", "go", "rust", "bash", "shell",
    # Data / ML
    "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "keras",
    "spark", "hadoop", "dbt", "airflow", "kafka", "flink",
    "machine learning", "deep learning", "nlp", "computer vision",
    "llm", "generative ai", "rag", "fine-tuning",
    # Cloud & Infra
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform",
    "ci/cd", "github actions", "jenkins",
    # Databases
    "postgresql", "mysql", "mongodb", "redis", "snowflake", "bigquery",
    "redshift", "databricks",
    # Analytics & BI
    "tableau", "power bi", "looker", "excel", "dax",
    # Scraping / Automation
    "selenium", "scrapy", "playwright", "beautiful soup", "requests",
    # Soft / General
    "communication", "collaboration", "problem solving", "agile", "scrum",
]

EMPLOYMENT_TYPE_MAP = {
    "full": "full-time",
    "part": "part-time",
    "contract": "contract",
    "freelance": "contract",
    "intern": "internship",
    "co-op": "internship",
    "temporary": "contract",
}

EXPERIENCE_KEYWORDS = {
    "entry": "entry-level",
    "junior": "entry-level",
    "associate": "entry-level",
    "mid": "mid-level",
    "senior": "senior",
    "staff": "senior",
    "principal": "senior",
    "lead": "lead",
    "manager": "manager",
    "director": "director",
    "vp": "executive",
    "vice president": "executive",
}


# ── 1. Deduplication ───────────────────────────────────────────────────────────
class DeduplicationPipeline:
    def open_spider(self, spider):
        self._seen_urls: set[str] = set()
        self.dropped = 0

    def process_item(self, item, spider):
        url = item.get("job_url", "")
        if url in self._seen_urls:
            self.dropped += 1
            logger.debug(f"Duplicate dropped: {url}")
            from scrapy.exceptions import DropItem
            raise DropItem(f"Duplicate URL: {url}")
        self._seen_urls.add(url)
        return item

    def close_spider(self, spider):
        logger.info(f"DeduplicationPipeline: dropped {self.dropped} duplicate(s)")


# ── 2. Normalisation ──────────────────────────────────────────────────────────
class NormalizationPipeline:
    def process_item(self, item, spider):
        # --- Job title ---
        item["job_title"] = _clean_text(item.get("job_title", ""))

        # --- Company ---
        item["company_name"] = _clean_text(item.get("company_name", ""))

        # --- Location ---
        raw_loc = _clean_text(item.get("location", ""))
        item["location"] = _normalise_location(raw_loc)

        # --- Department ---
        item["department"] = _clean_text(item.get("department", "N/A"))

        # --- Employment type ---
        raw_type = _clean_text(item.get("employment_type", ""))
        item["employment_type"] = _normalise_employment_type(raw_type)

        # --- Posted date ---
        item["posted_date"] = _normalise_date(item.get("posted_date", ""))

        # --- Description ---
        desc = _clean_text(item.get("job_description", ""))
        item["job_description"] = desc

        # --- Skills (extract from description if not already set) ---
        existing_skills = item.get("required_skills") or []
        if not existing_skills and desc:
            existing_skills = _extract_skills(desc)
        item["required_skills"] = existing_skills

        # --- Experience level ---
        if not item.get("experience_level"):
            title = item.get("job_title", "")
            item["experience_level"] = _infer_experience(title + " " + desc)

        # --- Salary ---
        if not item.get("salary_range"):
            item["salary_range"] = _extract_salary(desc)

        # --- Metadata ---
        item["scraped_at"] = item.get("scraped_at") or datetime.utcnow().isoformat()

        return item


# ── 3. Export ──────────────────────────────────────────────────────────────────
class ExportPipeline:
    CSV_FIELDS = [
        "job_title", "company_name", "location", "department",
        "employment_type", "posted_date", "job_url", "job_description",
        "required_skills", "experience_level", "salary_range",
        "source_type", "scraped_at",
    ]

    def open_spider(self, spider):
        output_dir = Path(spider.settings.get("OUTPUT_DIR", "data/final"))
        output_dir.mkdir(parents=True, exist_ok=True)

        csv_path = output_dir / "jobs.csv"
        json_path = output_dir / "jobs.json"

        self._csv_file = open(csv_path, "w", newline="", encoding="utf-8")
        self._csv_writer = csv.DictWriter(
            self._csv_file,
            fieldnames=self.CSV_FIELDS,
            extrasaction="ignore",
        )
        self._csv_writer.writeheader()

        self._json_file = open(json_path, "w", encoding="utf-8")
        self._count = 0
        logger.info(f"ExportPipeline: writing to {csv_path} and {json_path}")

    def process_item(self, item, spider):
        row = dict(item)
        # Serialise list fields for CSV
        if isinstance(row.get("required_skills"), list):
            row["required_skills"] = "|".join(row["required_skills"])
        self._csv_writer.writerow(row)

        # Write original item (with list) as JSONL
        self._json_file.write(json.dumps(dict(item), ensure_ascii=False) + "\n")
        self._count += 1
        return item

    def close_spider(self, spider):
        self._csv_file.close()
        self._json_file.close()
        logger.info(f"ExportPipeline: exported {self._count} job record(s)")


# ── Helpers ────────────────────────────────────────────────────────────────────
def _clean_text(text: str) -> str:
    if not text:
        return ""
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _normalise_location(loc: str) -> str:
    if not loc:
        return "N/A"
    lower = loc.lower()
    if "remote" in lower:
        return "Remote"
    if "hybrid" in lower:
        return f"Hybrid — {loc}"
    return loc


def _normalise_employment_type(raw: str) -> str:
    if not raw:
        return "full-time"          # sensible default
    lower = raw.lower()
    for key, value in EMPLOYMENT_TYPE_MAP.items():
        if key in lower:
            return value
    return raw.lower()


def _normalise_date(raw: str) -> str:
    if not raw:
        return ""
    raw = raw.strip()
    # Already ISO-8601
    if re.match(r"\d{4}-\d{2}-\d{2}", raw):
        return raw
    # Try common formats
    for fmt in ("%B %d, %Y", "%b %d, %Y", "%d %B %Y", "%m/%d/%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(raw, fmt).date().isoformat()
        except ValueError:
            continue
    return raw


def _extract_skills(description: str) -> list[str]:
    lower_desc = description.lower()
    found = []
    for skill in SKILL_KEYWORDS:
        pattern = r"\b" + re.escape(skill) + r"\b"
        if re.search(pattern, lower_desc):
            found.append(skill)
    return found


def _infer_experience(text: str) -> str:
    lower = text.lower()
    for keyword, label in EXPERIENCE_KEYWORDS.items():
        if keyword in lower:
            return label
    return "N/A"


def _extract_salary(description: str) -> str:
    # Match patterns like $80,000 – $120,000 or £50k–£70k or $100K/yr
    patterns = [
        r"\$[\d,]+(?:K|k)?\s*[-–—to]+\s*\$[\d,]+(?:K|k)?(?:\s*/\s*(?:yr|year|mo|month))?",
        r"£[\d,]+(?:K|k)?\s*[-–—to]+\s*£[\d,]+(?:K|k)?",
        r"€[\d,]+(?:K|k)?\s*[-–—to]+\s*€[\d,]+(?:K|k)?",
        r"\$[\d,]+(?:K|k)?\s*(?:per year|per month|/yr|/year)?",
    ]
    for pattern in patterns:
        match = re.search(pattern, description, re.IGNORECASE)
        if match:
            return match.group().strip()
    return ""
