from typing import Any

import scrapy
from scrapy.http import Response
from typing_extensions import override


class GetCategoriesBooksSpider(scrapy.Spider):
    name: str = "get_categories_books"
    # SET CONFIG PER FILE
    custom_settings: Any = {
        "FEEDS": {
            "categories.json": {
                "format": "json",
                "encoding": "utf-8",
                "indent": 3,
                "overwrite": True,
            },
        },
    }
    allowed_domains: list[str] = ["books.toscrape.com"]
    start_urls: list[str] = ["https://books.toscrape.com"]

    @override
    def parse(self, response: Response):
        categories_name: list[str] = []

        for category in response.css(".nav li ul li a::text").getall():
            categories_name.append(category.strip())

        yield {"categories": categories_name}
