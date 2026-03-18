# Scrapy settings for job_scraper project

BOT_NAME = "job_scraper"
BOT_NAME = "job_scraper"
SPIDER_MODULES = ["job_scraper.spiders"]
NEWSPIDER_MODULE = "job_scraper.spiders"

USER_AGENT = (
    "JobMarketResearchBot/1.0 (University assignment; non-commercial)"
)

ROBOTSTXT_OBEY = False  # Some redirects break robots.txt fetching

DOWNLOAD_DELAY = 2
RANDOMIZE_DOWNLOAD_DELAY = True
CONCURRENT_REQUESTS = 2
CONCURRENT_REQUESTS_PER_DOMAIN = 1

AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 2
AUTOTHROTTLE_MAX_DELAY = 10
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0

RETRY_ENABLED = True
RETRY_TIMES = 2
RETRY_HTTP_CODES = [500, 502, 503, 504, 429]

ITEM_PIPELINES = {
    "job_scraper.pipelines.DeduplicationPipeline": 200,
    "job_scraper.pipelines.NormalizationPipeline": 300,
    "job_scraper.pipelines.ExportPipeline": 400,
}

# Fixed: removed %(output_dir)s interpolation which caused KeyError
FEEDS = {}

OUTPUT_DIR = "../data/final"

LOG_LEVEL = "INFO"
FEED_EXPORT_ENCODING = "utf-8"

SPIDER_MODULES = ["job_scraper.spiders"]
NEWSPIDER_MODULE = "job_scraper.spiders"

# ── Politeness ─────────────────────────────────────────────────────────────────
# Identify the bot honestly
USER_AGENT = (
    "JobMarketResearchBot/1.0 (University assignment; non-commercial; "
    "contact: student@example.com)"
)

# Obey robots.txt rules
ROBOTSTXT_OBEY = True

# Polite crawl rate — 1 request every 2 seconds
DOWNLOAD_DELAY = 2
RANDOMIZE_DOWNLOAD_DELAY = True        # Actual delay = 0.5x–1.5x DOWNLOAD_DELAY

# Limit concurrent requests
CONCURRENT_REQUESTS = 4
CONCURRENT_REQUESTS_PER_DOMAIN = 1

# ── AutoThrottle ───────────────────────────────────────────────────────────────
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 2
AUTOTHROTTLE_MAX_DELAY = 10
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0
AUTOTHROTTLE_DEBUG = False

# ── Retry ─────────────────────────────────────────────────────────────────────
RETRY_ENABLED = True
RETRY_TIMES = 2
RETRY_HTTP_CODES = [500, 502, 503, 504, 429]

# ── Pipelines ─────────────────────────────────────────────────────────────────
ITEM_PIPELINES = {
    "job_scraper.pipelines.DeduplicationPipeline": 200,
    "job_scraper.pipelines.NormalizationPipeline": 300,
    "job_scraper.pipelines.ExportPipeline": 400,
}

# ── Feed Exports ───────────────────────────────────────────────────────────────
FEEDS = {
    "%(output_dir)s/jobs.csv": {
        "format": "csv",
        "encoding": "utf-8",
        "store_empty": False,
        "overwrite": True,
    },
    "%(output_dir)s/jobs.json": {
        "format": "jsonlines",
        "encoding": "utf-8",
        "store_empty": False,
        "overwrite": True,
    },
}

# Output directory (override via -s OUTPUT_DIR=...)
OUTPUT_DIR = "data/final"

# ── Caching (dev only) ─────────────────────────────────────────────────────────
# HTTPCACHE_ENABLED = True
# HTTPCACHE_EXPIRATION_SECS = 3600
# HTTPCACHE_DIR = ".scrapy_cache"

# ── Logging ────────────────────────────────────────────────────────────────────
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s [%(name)s] %(levelname)s: %(message)s"

# ── Encoding ───────────────────────────────────────────────────────────────────
FEED_EXPORT_ENCODING = "utf-8"
