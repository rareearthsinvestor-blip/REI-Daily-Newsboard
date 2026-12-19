import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from email.utils import parsedate_to_datetime
import json
import re

FEED_URL = (
    "https://rareearthsinvestor.discussion.community/external"
    "?type=rss&qty=100&show=posts"
)

AUTHOR = "rareearthsinvestor"
MAX_POSTS = 8


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def clean_text(value):
    parser = TextExtractor()
    parser.feed(value or "")
    return " ".join(" ".join(parser.parts).split())


def get_posts():
    request = urllib.request.Request(
        FEED_URL,
        headers={
            "User-Agent": "REI-Daily-Newsboard/1.0",
            "Accept": "application/rss+xml, application/xml"
        }
    )

    try:
        with urllib.request.urlopen(
            request, timeout=30
        ) as response:
            content = response.read()

    except urllib.error.HTTPError as error:
        raise RuntimeError(
            f"Forum refused RSS request: HTTP {error.code}"
        ) from error

    root = ET.fromstring(content)
    selected = []
    seen = set()

    dc_creator = (
        "{http://purl.org/dc/elements/1.1/}creator"
    )

    for item in root.findall("./channel/item"):
        author = item.findtext(dc_creator, "").strip()

        if author.lower() != AUTHOR:
            continue

        title = item.findtext("title", "")
        message = item.findtext("description", "")
        link = item.findtext("link", "")
        date_text = item.findtext("pubDate", "")

        if not link or link in seen:
            continue

        seen.add(link)

        try:
            timestamp = parsedate_to_datetime(
                date_text
            ).timestamp()
        except (ValueError, TypeError):
            timestamp = 0

        selected.append({
            "title": clean_text(title),
            "commentary": clean_text(message),
            "date": date_text,
            "timestamp": timestamp,
            "url": link
        })

    selected.sort(
        key=lambda post: post["timestamp"],
        reverse=True
    )

    return selected[:MAX_POSTS]


if __name__ == "__main__":
    posts = get_posts()

    with open(
        "rei_latest_posts.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            posts,
            file,
            indent=2,
            ensure_ascii=False
        )

    print(f"Found {len(posts)} REI posts.")

    for post in posts:
        print("\n" + post["title"])
        print(post["commentary"][:180])
        print(post["url"])
