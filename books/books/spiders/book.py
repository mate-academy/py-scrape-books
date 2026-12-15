import scrapy
from scrapy.http import Response


class BookSpider(scrapy.Spider):
    name = "book"
    allowed_domains = ["books.toscrape.com"]
    start_urls = ["https://books.toscrape.com/"]


    def parse_book(self, response: Response):
        yield {
            "title": response.css('h1::text').get(),
            "price": response.css('.price_color::text').get(),
            "amount_in_stock": response.css('.instock.availability::text').getall()[1].strip(),
            "rating": response.css('p.star-rating::attr(class)').get().split()[1],
            "category": response.css('.breadcrumb li:nth-child(3) a::text').get(),
            "description": response.css("#product_description + p::text").get(),
            "upc": response.css('.table.table-striped tr:nth-child(1) td::text').get(),
        }

    def parse(self, response: Response):
        for book_link in response.css("h3 a::attr(href)").getall():
            yield response.follow(book_link, callback=self.parse_book)

        next_page = response.css("li.next a::attr(href)").get()
        if next_page is not None:
            yield response.follow(next_page, callback=self.parse)
