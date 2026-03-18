# Job Market Intelligence Scraper

**Course:** Tools & Techniques for Data Science  
**Assignment:** #1 — Web Scraping & Workflow Automation  
**University:** University of Central Punjab — Faculty of IT & CS

---

## Overview

This project builds an end-to-end job market data pipeline that:

1. Uses **Selenium** to automate browser interaction with public job boards (Greenhouse, Lever, Ashby) and collect job detail page URLs.
2. Uses **Scrapy** to crawl each collected URL and extract structured job data.
3. Exports a clean dataset to `data/final/jobs.csv` and `jobs.json`.
4. Runs an **analysis script** that answers practical hiring trend questions.

All scraping targets are **publicly available pages** with no login, CAPTCHA bypass, or private data access.

---

## Project Structure

```
job_scraper/
├── selenium/
│   └── job_link_collector.py       # Browser automation — collects job URLs
├── scrapy_project/
│   └── job_scraper/
│       ├── spiders/
│       │   └── job_detail_spider.py  # Scrapy spider — extracts job details
│       ├── items.py                  # Data schema / field definitions
│       ├── pipelines.py              # Dedup → Normalize → Export pipelines
│       └── settings.py              # Scrapy configuration
├── data/
│   ├── raw/
│   │   └── job_links.csv            # Intermediate: URLs from Selenium
│   └── final/
│       ├── jobs.csv                 # Final dataset (CSV)
│       └── jobs.json                # Final dataset (JSONL)
├── analysis/
│   └── job_analysis.py              # Summary metrics and report generator
├── docs/
│   ├── analysis_report.md           # Generated hiring insights report
│   └── assumptions.md               # Data source notes and assumptions
├── README.md
├── requirements.txt
└── .gitignore
```

---

## Setup

### Prerequisites
- Python 3.10+
- Google Chrome + ChromeDriver (managed automatically via `webdriver-manager`)

### Install dependencies

```bash
pip install -r requirements.txt
```

---

## Usage

### Step 1 — Collect job links with Selenium

```bash
python selenium/job_link_collector.py
```

Optional filters:
```bash
python selenium/job_link_collector.py --role "Data Analyst" --no-headless
```

Output: `data/raw/job_links.csv`

### Step 2 — Scrape job details with Scrapy

```bash
cd scrapy_project
scrapy crawl job_detail
```

Output: `data/final/jobs.csv` and `data/final/jobs.json`

### Step 3 — Analyse the dataset

```bash
python analysis/job_analysis.py
```

Output: console summary + `docs/analysis_report.md`

---

## Data Sources

| Source | Platform | URL Pattern |
|--------|----------|-------------|
| Anthropic | Greenhouse | `boards.greenhouse.io/anthropic` |
| Stripe | Greenhouse | `boards.greenhouse.io/stripe` |
| Figma | Greenhouse | `boards.greenhouse.io/figma` |
| Linear | Ashby | `jobs.ashbyhq.com/linear` |
| Notion | Lever | `jobs.lever.co/notion` |

All sources are public, require no authentication, and are scraped with polite delays (`DOWNLOAD_DELAY = 2`).

---

## Data Fields Collected

| Field | Required | Description |
|-------|----------|-------------|
| `job_title` | ✅ | Exact posting title |
| `company_name` | ✅ | Company name |
| `location` | ✅ | City / remote / hybrid |
| `department` | ✅ | Team / department |
| `employment_type` | ✅ | Full-time / internship / contract |
| `posted_date` | ✅ | ISO-8601 date |
| `job_url` | ✅ | Canonical detail URL |
| `job_description` | ✅ | Cleaned description text |
| `required_skills` | ✅ | Extracted keyword list |
| `experience_level` | Optional | Entry / Mid / Senior |
| `salary_range` | Optional | Salary if publicly listed |

---

## GitHub Workflow

### Branch strategy

```
main        ← Stable final submission
develop     ← Integration branch (all features merged here first)
feature/*   ← Task-specific branches
bugfix/*    ← Bug fix branches
release/*   ← Final submission tag
```

### Branching commands

```bash
# Initialise
git init && git checkout -b main
git checkout -b develop

# New feature
git checkout -b feature/selenium-search develop
# ... commit work ...
git push origin feature/selenium-search
# Open Pull Request → develop on GitHub

# After PR approval
git checkout develop && git merge feature/selenium-search

# Final release
git checkout main && git merge develop
git tag -a v1.0 -m "Assignment 1 final submission"
git push origin main --tags
```

### Commit message convention

```
✅  Add Selenium filtering for location
✅  Parse skills section from job detail page
✅  Fix duplicate URL handling in Scrapy pipeline
❌  update code
❌  changes
❌  final work
```

---

## Compliance & Ethics

- Only public pages are scraped (no login, no CAPTCHA bypass)
- `ROBOTSTXT_OBEY = True` in Scrapy settings
- `DOWNLOAD_DELAY = 2` seconds between requests
- No personal candidate data or contact information collected
- Bot identified honestly in `User-Agent` header

---

## Results Summary

See `docs/analysis_report.md` for the full hiring trends report after running the pipeline.
