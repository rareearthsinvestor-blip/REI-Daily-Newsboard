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
