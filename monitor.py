import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

TG_TOKEN = os.environ["TG_TOKEN"]
TG_CHAT_ID = os.environ["TG_CHAT_ID"]

URL = "https://www.reddit.com/r/forhire+slavelabour+freelance_forhire+Jobs4Bitcoins/new.json?limit=25"
HEADERS = {"User-Agent": "python:lead-hunter-bot:v1.0 (by /u/freelance_dev)"}

KEYWORDS = [
    "website", "landing", "frontend", "react", "html", "bot",
    "telegram", "script", "scraper", "python", "automation", "api", "fix",
]
MAX_AGE_SECONDS = 25 * 60


def fetch_posts():
    req = urllib.request.Request(URL, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return [child["data"] for child in data["data"]["children"]]
    except urllib.error.HTTPError as e:
        print(f"Reddit HTTP error: {e.code} {e.reason}")
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError) as e:
        print(f"Reddit request failed: {e}")
    return []


def is_match(post, now):
    title = post.get("title", "").lower()
    if "[hiring]" not in title:
        return False
    text = title + " " + (post.get("selftext") or "").lower()
    if not any(word in text for word in KEYWORDS):
        return False
    return now - post.get("created_utc", 0) <= MAX_AGE_SECONDS


def send_telegram(text):
    url = f"https://api.telegram.org/bot{TG_TOKEN}/sendMessage"
    payload = urllib.parse.urlencode({
        "chat_id": TG_CHAT_ID,
        "text": text,
        "disable_web_page_preview": "true",
    }).encode("utf-8")
    req = urllib.request.Request(url, data=payload, method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        resp.read()


def main():
    now = time.time()
    posts = fetch_posts()
    for post in posts:
        if not is_match(post, now):
            continue
        title = post.get("title", "")
        body = (post.get("selftext") or "")[:300]
        link = "https://www.reddit.com" + post.get("permalink", "")
        message = f"{title}\n\n{body}\n\n{link}"
        send_telegram(message)
        time.sleep(1)


if __name__ == "__main__":
    main()
