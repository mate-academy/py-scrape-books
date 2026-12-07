import re
from typing import Any, Iterator

import scrapy
from scrapy.http import Response


RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


class BooksSpider(scrapy.Spider):
    name = "books"
    allowed_domains = ["books.toscrape.com"]
    start_urls = ["https://books.toscrape.com/"]

    def parse(self, response: Response) -> Iterator[Any]:
        book_links = response.css(
            "article.product_pod h3 a::attr(href)"
        ).getall()
        for link in book_links:
            yield response.follow(link, callback=self.parse_book)

        next_page = response.css("li.next a::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def parse_book(self, response: Response) -> Iterator[dict[str, Any]]:
        yield {
            "title": self._extract_title(response),
            "price": self._extract_price(response),
            "amount_in_stock": self._extract_stock(response),
            "rating": self._extract_rating(response),
            "category": self._extract_category(response),
            "description": self._extract_description(response),
            "upc": self._extract_upc(response),
        }

    def _extract_title(self, response: Response) -> str | None:
        title = response.css("div.product_main h1::text").get()
        return title.strip() if title else None

    def _extract_price(self, response: Response) -> str | None:
        price = response.css("div.product_main p.price_color::text").get()
        return price.strip() if price else None

    def _extract_stock(self, response: Response) -> int:
        stock_text = response.css(
            "div.product_main p.instock.availability::text"
        ).getall()
        joined = " ".join(part.strip() for part in stock_text if part.strip())
        match = re.search(r"\((\d+)\s+available\)", joined)
        return int(match.group(1)) if match else 0

    def _extract_rating(self, response: Response) -> int | None:
        rating_classes = (
            response.css("div.product_main p.star-rating::attr(class)")
            .get("")
            .split()
        )
        for cls in rating_classes:
            if cls in RATING_MAP:
                return RATING_MAP[cls]
        return None

    def _extract_category(self, response: Response) -> str | None:
        # Breadcrumb items: Home [0] -> Category [1] -> Book Title [2]
        crumbs = response.css("ul.breadcrumb li a::text").getall()
        if len(crumbs) >= 2:
            return crumbs[1].strip()
        return None

    def _extract_description(self, response: Response) -> str:
        desc = response.css(
            "#product_description + p::text"
        ).get()
        return desc.strip() if desc else ""

    def _extract_upc(self, response: Response) -> str | None:
        upc = response.xpath(
            "//table[contains(@class, 'table-striped')]"
            "//th[normalize-space()='UPC']/following-sibling::td[1]/text()"
        ).get()
        return upc.strip() if upc else None
