from pathlib import Path

import scrapy
from scrapy.http import Response
from typing_extensions import override


class QuotesSpider(scrapy.Spider):
    name: str = "quotes"
    start_urls: list[str] = [
        "https://quotes.toscrape.com/page/1/",
        "https://quotes.toscrape.com/page/2/",
    ]

    @override
    def parse(self, response: Response) -> None:
        page: str = response.url.split("/")[-2]
        filename: str = f"quotes-{page}.html"
        _ = Path(filename).write_bytes(response.body)
