import scrapy
from scrapy.http import Response
from typing_extensions import override


class GetBooksWithCategoryArgSpider(scrapy.Spider):
    name: str = "get_books_with_category_arg"
    allowed_domains: list[str] = ["books.toscrape.com"]
    start_urls: list[str] = ["https://books.toscrape.com"]

    @override
    def parse(self, response: Response):
        pass
