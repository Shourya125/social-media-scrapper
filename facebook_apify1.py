# facebook.py
import requests
import time
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv
import os

load_dotenv()

APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN")
ACTOR_ID = "apify~facebook-posts-scraper"
BASE_URL = "https://api.apify.com/v2"

def scrape_facebook(profile_url, max_posts=40):
    # ---------------- Start Actor ----------------
    run_url = f"{BASE_URL}/acts/{ACTOR_ID}/runs"

    input_payload = {
        "startUrls": [{"url": profile_url}],
        "resultsLimit": max_posts
    }

    r = requests.post(
        run_url,
        params={"token": APIFY_API_TOKEN},
        json=input_payload,
        timeout=60
    )
    r.raise_for_status()

    run_id = r.json()["data"]["id"]

    # ---------------- Wait for Completion ----------------
    status_url = f"{BASE_URL}/actor-runs/{run_id}"

    while True:
        s = requests.get(status_url, params={"token": APIFY_API_TOKEN}).json()
        status = s["data"]["status"]

        if status == "SUCCEEDED":
            dataset_id = s["data"]["defaultDatasetId"]
            break
        if status in ("FAILED", "ABORTED"):
            raise RuntimeError("Facebook scrape failed")

        time.sleep(5)

    # ---------------- Fetch Dataset ----------------
    dataset_url = f"{BASE_URL}/datasets/{dataset_id}/items"
    posts = requests.get(
        dataset_url,
        params={"token": APIFY_API_TOKEN, "clean": "true"},
        timeout=60
    ).json()

    # ---------------- Filter Last 7 Days ----------------
    now = datetime.now(timezone.utc)
    seven_days_ago = now - timedelta(days=7)

    result = []

    for post in posts:
        ts = post.get("timestamp")
        if not ts:
            continue

        if isinstance(ts, (int, float)):
            post_time = datetime.fromtimestamp(
                ts / 1000 if ts > 1e12 else ts,
                tz=timezone.utc
            )
        else:
            continue

        if post_time < seven_days_ago:
            continue

        result.append({
            "profile_url": profile_url,
            "post_id": post.get("postId"),
            "post_url": post.get("url"),
            "posted_at": int(post_time.timestamp()),
            "text": post.get("text"),
            "post_type": post.get("type"),
            "likes": post.get("likes", 0),
            "comments": post.get("comments", 0),
            "shares": post.get("shares", 0),
            "media": post.get("attachments")
        })

    return result
