"""Send the newest Hacker News posts about a keyword as ntfy notifications."""

import os
import sys

import httpx
from dotenv import load_dotenv

HN_URL = "https://hn.algolia.com/api/v1/search_by_date"
NTFY_URL = "https://ntfy.sh"


def get_new_posts(keyword):
    """Ask Hacker News for the 3 newest posts matching the keyword."""
    params = {"query": keyword, "tags": "story", "hitsPerPage": 3}
    response = httpx.get(HN_URL, params=params, timeout=10)
    response.raise_for_status()  # stop with an error if the request failed
    return response.json()["hits"]


def send_notification(topic, post):
    """Send one post to your ntfy topic."""
    link = f"https://news.ycombinator.com/item?id={post['objectID']}"
    response = httpx.post(
        f"{NTFY_URL}/{topic}",
        content=post["title"].encode("utf-8"),
        headers={"Click": link},  # tapping the notification opens the post
        timeout=10,
    )
    response.raise_for_status()


def main():
    load_dotenv()  # read settings from the .env file
    keyword = os.getenv("KEYWORD", "python")
    dry_run = "--dry-run" in sys.argv  # show the posts without sending them

    for post in get_new_posts(keyword):
        print(ascii(post["title"]) if dry_run else f"Sending post {post['objectID']}")
        if not dry_run:
            send_notification(os.environ["NTFY_TOPIC"], post)


if __name__ == "__main__":
    main()
