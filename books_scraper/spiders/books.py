from collections.abc import Iterator

import scrapy
from scrapy.http import Response
from scrapy.selector import SelectorList

from books_scraper.items import Book


RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


class BooksSpider(scrapy.Spider):
    name = "books"
    allowed_domains = ["books.toscrape.com"]
    start_urls = ["https://books.toscrape.com/"]

    def parse(
        self, response: Response, **kwargs
    ) -> Iterator[scrapy.Request]:
        yield from response.follow_all(
            css="article.product_pod h3 a", callback=self.parse_book
        )

        next_page = response.css("li.next a::attr(href)").get()
        if next_page is not None:
            yield response.follow(next_page, callback=self.parse)

    def parse_book(self, response: Response) -> Iterator[Book]:
        yield Book(
            title=response.css(".product_main h1::text").get(),
            price=self._get_price(response),
            amount_in_stock=self._get_amount_in_stock(response),
            rating=self._get_rating(response),
            category=self._get_category(response),
            description=response.css("#product_description + p::text").get(),
            upc=self._get_product_info(response, "UPC").get(),
        )

    @staticmethod
    def _get_price(response: Response) -> float:
        price = response.css(".product_main .price_color::text").re_first(
            r"[\d.]+"
        )
        return float(price)

    def _get_amount_in_stock(self, response: Response) -> int:
        availability = self._get_product_info(response, "Availability")
        return int(availability.re_first(r"\d+"))

    @staticmethod
    def _get_rating(response: Response) -> int:
        rating_classes = response.css(
            ".product_main .star-rating::attr(class)"
        ).get()
        return RATINGS[rating_classes.split()[-1]]

    @staticmethod
    def _get_category(response: Response) -> str:
        return response.css(".breadcrumb li:nth-child(3) a::text").get()

    @staticmethod
    def _get_product_info(response: Response, name: str) -> SelectorList:
        return response.xpath(
            "//th[text()=$name]/following-sibling::td/text()", name=name
        )
