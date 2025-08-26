import fastfeedparser
import newspaper
import asyncio

feed_url = "https://www.aljazeera.com/xml/rss/all.xml"


def fetch_article(article_url):
    article = newspaper.Article(article_url)
    article.download()
    article.parse()
    return article


async def scrape_news(feed_url: str):
    # articles = []
    tasks = []
    feed: fastfeedparser.FastFeedParserDict = fastfeedparser.parse(feed_url)

    loop = asyncio.get_running_loop()
    for entry in feed.entries:
        tasks.append(loop.run_in_executor(None, fetch_article, entry.link))

    articles = await asyncio.gather(*tasks)
    articles = [
        {
            "title": article.title,
            "author": article.authors,
            "publish_date": article.publish_date,
            "content": article.text,
        }
        for article in articles
    ]

    return articles or []


async def print_articles():
    articles = await scrape_news(feed_url)
    for index, article in enumerate(articles):
        print(str(index) + ".")
        print("Title:", article["title"])
        print("Author:", article["author"])
        print("Publish Date:", article["publish_date"])
        print("Content:", article["content"])
        print(30 * "-")


asyncio.run(print_articles())
