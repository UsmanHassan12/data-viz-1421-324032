import scrapy


class QuoteItem(scrapy.Item):
    text = scrapy.Field()
    author = scrapy.Field()
    tags = scrapy.Field()


class QuotesSpider(scrapy.Spider):
    name = "quotes"
    start_urls = ["https://quotes.toscrape.com/"]
    custom_settings = {
        "USER_AGENT": "DataViz course lab (Preston University)",
        "ROBOTSTXT_OBEY": True,
        "DOWNLOAD_DELAY": 0.5,
        "LOG_LEVEL": "WARNING",
    }

    def parse(self, response):
        # one item per quote on this page
        for q in response.css("div.quote"):
            yield QuoteItem(
                text=q.css("span.text::text").get(),
                author=q.css("small.author::text").get(),
                tags=q.css("a.tag::text").getall(),
            )

        # follow the Next button back into this same method
        next_page = response.css("li.next a::attr(href)").get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)
