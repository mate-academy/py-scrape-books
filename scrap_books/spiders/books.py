from typing import Generator

import scrapy
from scrapy import Request
from scrapy.http import Response

RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


class BooksSpider(scrapy.Spider):
    name = "books"
    allowed_domains = ["books.toscrape.com"]
    start_urls = ["https://books.toscrape.com/index.html"]

    def parse(self, response: Response) -> Generator[Request, None, None]:
        for book_url in response.css(".product_pod h3 a::attr(href)").getall():
            yield response.follow(book_url, callback=self.parse_book)

        next_page = response.css(".next a::attr(href)").get()
        if next_page is not None:
            yield response.follow(next_page, callback=self.parse)

    def parse_book(self, response: Response) -> Generator[dict, None, None]:
        product = response.css(".product_main")
        yield {
            "title": product.css("h1::text").get(),
            "price": float(
                product.css(".price_color::text").get().replace("£", "")
            ),
            "amount_in_stock": "".join(
                product.css(".instock.availability::text").getall()
            ).strip(),
            "rating": RATINGS.get(
                product.css(".star-rating::attr(class)").get().split()[-1]
            ),
            "category": response.css(".breadcrumb li a::text").getall()[-1],
            "description": response.css(
                "#product_description + p::text"
            ).get(default=""),
            "upc": response.css(".table.table-striped td::text").get(),
        }
