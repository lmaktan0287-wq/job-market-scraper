"""
Scrapy Items for the Job Scraper project.
Defines the data schema for each scraped job record.
"""

import scrapy


class JobItem(scrapy.Item):
    # ── Required Fields ────────────────────────────────────────────────────────
    job_title        = scrapy.Field()   # Exact posting title
    company_name     = scrapy.Field()   # Company or page metadata
    location         = scrapy.Field()   # City / country / remote / hybrid / on-site
    department       = scrapy.Field()   # Engineering, Product, Operations, etc.
    employment_type  = scrapy.Field()   # Full-time, contract, internship, part-time
    posted_date      = scrapy.Field()   # Posting date (ISO-8601 string where available)
    job_url          = scrapy.Field()   # Canonical detail page URL
    job_description  = scrapy.Field()   # Main description text (cleaned)
    required_skills  = scrapy.Field()   # List of extracted skill keywords

    # ── Optional Fields ────────────────────────────────────────────────────────
    experience_level = scrapy.Field()   # Entry / Mid / Senior / Lead (if parseable)
    salary_range     = scrapy.Field()   # Salary string if publicly listed

    # ── Metadata ───────────────────────────────────────────────────────────────
    source_type      = scrapy.Field()   # greenhouse | lever | ashby
    scraped_at       = scrapy.Field()   # UTC timestamp of scrape
