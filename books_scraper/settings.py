BOT_NAME = "books_scraper"

SPIDER_MODULES = ["books_scraper.spiders"]
NEWSPIDER_MODULE = "books_scraper.spiders"

ADDONS = {}

ROBOTSTXT_OBEY = True

CONCURRENT_REQUESTS_PER_DOMAIN = 8
DOWNLOAD_DELAY = 0

FEED_EXPORT_ENCODING = "utf-8"
FEEDS = {
    "books.jl": {"format": "jsonlines", "overwrite": True},
}
