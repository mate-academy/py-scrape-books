BOT_NAME = "books_crawler"

SPIDER_MODULES = ["books_crawler.spiders"]
NEWSPIDER_MODULE = "books_crawler.spiders"

ROBOTSTXT_OBEY = True

REQUEST_FINGERPRINTER_IMPLEMENTATION = "2.7"
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
FEED_EXPORT_ENCODING = "utf-8"

DOWNLOAD_DELAY = 0.25
LOG_LEVEL = "INFO"
