import re
import scrapy
from scrapy.exceptions import DropItem

RATING_WORDS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


class CleanPipeline:
    """Price -> float, availability -> stock number, rating word -> 1..5."""

    def process_item(self, item, spider=None):
        item["price"] = float(re.search(r"[\d.]+", item["price"]).group())
        match = re.search(r"\((\d+) available\)", item["availability"])
        item["stock"] = int(match.group(1)) if match else 0
        item["rating"] = RATING_WORDS[item["rating"]]
        return item


class BudgetPipeline:
    """Drop every book that costs more than £50."""

    def process_item(self, item, spider=None):
        if item["price"] > 50:
            raise DropItem(f"Too expensive: {item['title']} (£{item['price']})")
        return item


class MysterySpider(scrapy.Spider):
    name = "mystery"
    start_urls = ["https://books.toscrape.com/catalogue/category/books/mystery_3/index.html"]
    custom_settings = {
        "USER_AGENT": "DataViz course lab (Preston University)",
        "ROBOTSTXT_OBEY": True,
        "DOWNLOAD_DELAY": 0.5,
        "LOG_LEVEL": "WARNING",
        "ITEM_PIPELINES": {CleanPipeline: 300, BudgetPipeline: 400},
        "HTTPCACHE_ENABLED": True,
        "DROPITEM_LOG_LEVEL": "INFO",   # keep dropped-item messages out of the WARNING output
    }

    def parse(self, response):
        for book in response.css("article.product_pod"):
            link = book.css("h3 a::attr(href)").get()
            rating = book.css("p.star-rating::attr(class)").get().split()[-1]
            yield response.follow(link, callback=self.parse_book, cb_kwargs={"rating": rating})

        next_page = response.css("li.next a::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def parse_book(self, response, rating):
        availability = " ".join(response.css("div.product_main p.availability::text").getall())
        yield {
            "title": response.css("div.product_main h1::text").get(),
            "price": response.css("div.product_main p.price_color::text").get(),
            "upc": response.xpath('//th[text()="UPC"]/following-sibling::td/text()').get(),
            "availability": " ".join(availability.split()),
            "rating": rating,
        }
