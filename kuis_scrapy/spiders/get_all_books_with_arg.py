import scrapy
from scrapy.http import Response
from typing_extensions import Any, override


class GetAllBooksWithPageArgSpider(scrapy.Spider):
    name: str = "get_all_books_with_arg"
    # SET CONFIG PER FILE
    custom_settings: Any = {
        "FEEDS": {
            "all_books_with_arg.json": {
                "format": "json",
                "encoding": "utf-8",
                "indent": 3,
                "overwrite": True,
            },
        },
    }
    allowed_domains: list[str] = ["books.toscrape.com"]

    def __init__(
        self,
        max_page: str | None = None,
        group: bool | None = None,
        *args: Any,
        **kwargs: Any
    ) -> None:
        super().__init__(*args, **kwargs)
        self.max_page: int | None = int(max_page) if max_page else None
        self.group: bool | None = (
            str(group).lower() == "true" if group is not None else False
        )

    @override
    async def start(self):
        yield scrapy.Request(
            url="https://books.toscrape.com/", callback=self.parse, meta={"page": 1}
        )

    @override
    def parse(self, response: Response) -> Any:
        current_page = response.meta["page"]

        if self.group:
            yield from self.parse_group(current_page, response)
        else:
            yield from self.parse_raw(response)

        # page2.html
        next_url_page = response.css(".next a::attr(href)").get()
        if not next_url_page:
            return

        # ada max_page dan current page masih >= dari max_page
        if self.max_page is not None and current_page >= self.max_page:
            return

        # https://books.toscrape.com/ + page2.html
        # 1 domain sama
        # # google ke google
        yield response.follow(
            next_url_page, callback=self.parse, meta={"page": current_page + 1}
        )

        # /page2.html
        # req ke domain yang berbeda
        # google ke instagram
        # yield scrapy.Request(next_url_page)

    def parse_raw(self, response: Response):
        for book in response.css("article.product_pod"):
            yield {
                "title": book.css("h3 a::attr(title)").get(),
                "price": book.css(".price_color::text").get(),
            }

    def parse_group(self, current_page: int, response: Response):
        books: list[dict[Any, Any]] = []
        for book in response.css("article.product_pod"):
            books.append(
                {
                    "title": book.css("h3 a::attr(title)").get(),
                    "price": book.css(".price_color::text").get(),
                }
            )

        yield {"page": current_page, "books": books}
