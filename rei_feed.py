
import urllib.request
import json
import re
import html
from html.parser import HTMLParser
from datetime import datetime, timezone

FEED_URL = (
    "https://rareearthsinvestor.discussion.community/external"
    "?version=2&type=js&callback=showFeed&qty=50&show=posts"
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
    parser.feed(html.unescape(value or ""))
    return " ".join(" ".join(parser.parts).split())


def get_posts():
    request = urllib.request.Request(
        FEED_URL,
        headers={"User-Agent": "REI-Daily-Newsboard/1.0"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        content = response.read().decode("utf-8-sig")

    match = re.search(r"\bvar\s+threads\s*=", content)
    if not match:
        raise ValueError("Forum feed did not contain threads data.")

    threads, _ = json.JSONDecoder().raw_decode(
        content[match.end():].lstrip()
    )

    selected = []
    seen = set()

    for thread in threads:
        post = thread.get("post") or {}
        if post.get("author", "").lower() != AUTHOR:
            continue

        post_id = post.get("postid")
        if post_id is None or post_id in seen:
            continue

        seen.add(post_id)
        selected.append({
            "id": post_id,
            "title": clean_text(thread.get("title", "")),
            "commentary": clean_text(post.get("message", "")),
            "date": post.get("date", thread.get("date", 0)),
            "url": thread.get("url", "")
        })

    selected.sort(key=lambda p: p["date"], reverse=True)
    return selected[:MAX_POSTS]


if __name__ == "__main__":
    posts = get_posts()

    with open("rei_latest_posts.json", "w", encoding="utf-8") as file:
        json.dump(posts, file, indent=2, ensure_ascii=False)

    print(f"Found {len(posts)} REI posts.")

    for post in posts:
        print("\n" + post["title"])
        print(post["commentary"][:180])
        print(post["url"])
