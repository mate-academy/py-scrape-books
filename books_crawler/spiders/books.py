import re
from typing import Any, Generator, Optional

import scrapy
from scrapy.http import Response

from books_crawler.items import BookItem


class BooksSpider(scrapy.Spider):
    name = "books"
    allowed_domains = ["books.toscrape.com"]
    start_urls = ["https://books.toscrape.com/"]

    RATING_MAP = {
        "One": 1,
        "Two": 2,
        "Three": 3,
        "Four": 4,
        "Five": 5,
    }

    def parse(self, response: Response) -> Generator[Any, None, None]:
        """Collect book links on the current page and follow pagination."""
        book_links = response.css(
            "article.product_pod h3 a::attr(href)"
        ).getall()
        for link in book_links:
            yield response.follow(link, callback=self.parse_book)

        next_page = response.css("li.next a::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def parse_book(
        self, response: Response
    ) -> Generator[BookItem, None, None]:
        """Parse detailed information from a single book page."""
        item = BookItem()

        item["title"] = response.css("div.product_main h1::text").get()
        item["price"] = self._parse_price(response)
        item["amount_in_stock"] = self._parse_stock(response)
        item["rating"] = self._parse_rating(response)
        item["category"] = self._parse_category(response)
        item["description"] = self._parse_description(response)
        item["upc"] = self._parse_upc(response)

        yield item

    def _parse_price(self, response: Response) -> Optional[float]:
        raw_price = response.css("div.product_main p.price_color::text").get()
        return float(raw_price.replace("£", "")) if raw_price else None

    def _parse_stock(self, response: Response) -> int:
        stock_texts = response.css(
            "div.product_main p.instock.availability::text"
        ).getall()
        full_text = "".join(stock_texts).strip()
        match = re.search(r"\((\d+)\s+available\)", full_text)
        return int(match.group(1)) if match else 0

    def _parse_rating(self, response: Response) -> Optional[int]:
        rating_class = response.css(
            "div.product_main p.star-rating::attr(class)"
        ).get()
        if not rating_class:
            return None
        rating_word = rating_class.split()[-1]
        return self.RATING_MAP.get(rating_word)

    def _parse_category(self, response: Response) -> Optional[str]:
        breadcrumbs = response.css("ul.breadcrumb li a::text").getall()
        return breadcrumbs[2].strip() if len(breadcrumbs) > 2 else None

    def _parse_description(self, response: Response) -> str:
        desc = response.css("#product_description ~ p::text").get()
        return desc.strip() if desc else ""

    def _parse_upc(self, response: Response) -> Optional[str]:
        return response.xpath(
            "//th[text()='UPC']/following-sibling::td/text()"
        ).get()
