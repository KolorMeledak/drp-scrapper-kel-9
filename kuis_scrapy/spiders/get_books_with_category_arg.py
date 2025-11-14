from collections.abc import Iterator

import scrapy
from scrapy.http import Request, Response
from typing_extensions import Any, override

Item = dict[str, str | None]


class GetBooksWithCategoryArgSpider(scrapy.Spider):
    custom_settings: Any = {
        "FEEDS": {
            "books_with_categories.json": {
                "format": "json",
                "encoding": "utf-8",
                "indent": 3,
                "overwrite": True,
            },
        },
    }
    name: str = "get_books_with_category_arg"
    allowed_domains: list[str] = ["books.toscrape.com"]
    start_urls: list[str] = ["https://books.toscrape.com"]
    category: str | None

    # Constructor untuk argumen
    def __init__(self, category: str | None = None, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        if category:
            self.category = category.strip().replace(" ", "-").replace("_", "-").lower()
        else:
            self.category = None

    # parsing mencari kategori
    @override
    def parse(self, response: Response):
        if not self.category:
            self.logger.error("Wajib menggunakan argumen -a category = 'travel'")
            return

        for category_html in response.css(".nav li ul li a"):
            category_raw = category_html.css("::text").get()

            # Ngecek kalo si raw itu ada
            if category_raw is not None:
                category = (
                    category_raw.strip().replace(" ", "-").replace("_", "-").lower()
                )
            else:
                self.logger.warning("Category text tidak ditemukan pada HTML")
                return

            category = category_raw.strip().replace(" ", "-").replace("_", "-").lower()
            if category == self.category:
                category_link = category_html.attrib["href"]
                yield response.follow(category_link, callback=self.parse_book)

    def parse_book(self, response: Response) -> Iterator[Request | Item]:
        for book in response.css(".product_pod"):
            book_title = book.css("h3 a::attr(title)").get()
            yield {"title": book_title}

        # Cek apakah ada tombol next atau engga
        yield from self.parse_next_page(response)

    def parse_next_page(self, response: Response) -> Iterator[Request]:
        next_url = response.css(".next a::attr(href)").get()
        if not next_url:
            return
        yield response.follow(next_url, callback=self.parse_book)
