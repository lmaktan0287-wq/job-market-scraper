# Data Sources, Assumptions & Setup Notes

## Selected Job Sources

All sources are publicly accessible without authentication.

### 1. Anthropic (Greenhouse)
- **URL:** https://boards.greenhouse.io/anthropic
- **Why selected:** Leading AI company with active technical hiring; roles include Data Analyst, ML Engineer, Software Engineer
- **Notes:** Greenhouse boards render all listings on a single paginated page; no JavaScript infinite scroll required

### 2. Stripe (Greenhouse)
- **URL:** https://boards.greenhouse.io/stripe  
- **Why selected:** Large fintech company with a broad range of technical and data roles globally
- **Notes:** Department and location filters available via URL query parameters

### 3. Figma (Greenhouse)
- **URL:** https://boards.greenhouse.io/figma
- **Why selected:** Product-led company with engineering, design, and analytics openings
- **Notes:** Ashby was initially considered but Greenhouse was confirmed for Figma

### 4. Linear (Ashby)
- **URL:** https://jobs.ashbyhq.com/linear
- **Why selected:** Modern SaaS company using Ashby ATS; useful for testing the Ashby parser
- **Notes:** Ashby is a React SPA — page source includes SSR HTML for most fields; JSON-LD structured data available for some listings

### 5. Notion (Lever)
- **URL:** https://jobs.lever.co/notion
- **Why selected:** Widely known productivity tool; Lever ATS provides clean structured metadata in `.posting-categories` elements
- **Notes:** No pagination required; all postings visible on one scroll

---

## Technical Assumptions

1. **Selenium runs with Chrome in headless mode** by default. The `--no-headless` flag can be used to observe the browser during development.

2. **`webdriver-manager`** automatically downloads the correct ChromeDriver version; no manual setup is needed.

3. **DOWNLOAD_DELAY = 2 seconds** is used throughout. This is conservative and polite for public boards that are not under significant traffic pressure.

4. **`ROBOTSTXT_OBEY = True`** — if a source's `robots.txt` disallows scraping, that source is automatically skipped.

5. **Skills extraction** uses a keyword list defined in `pipelines.py`. This is a best-effort approach; production systems would use NLP-based NER models.

6. **Posted dates** are not always visible on Greenhouse/Lever/Ashby boards. When unavailable, the field is left empty rather than fabricated.

7. **Salary data** is extracted via regex from the job description text where it appears; it is optional and not always present.

8. **Duplicate URLs** are dropped at the pipeline level — if the same job URL is encountered from multiple sources, only the first occurrence is retained.

---

## Environment Setup

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

Tested on Python 3.11, Scrapy 2.11, Selenium 4.18, Chrome 122.
