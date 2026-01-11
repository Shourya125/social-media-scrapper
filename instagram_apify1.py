import requests
import time
from datetime import datetime, timedelta, timezone
from dateutil import parser
from dotenv import load_dotenv
import os

load_dotenv()   

# ======================================================
# CONFIG
# ======================================================
APIFY_API_TOKEN = os.getenv("APIFY_API_TOKEN")
INSTAGRAM_USERNAME = "narendramodi"
MAX_POSTS_TO_FETCH = 200

# ======================================================
# CONSTANTS
# ======================================================
ACTOR_ID = "apify~instagram-scraper"
BASE_URL = "https://api.apify.com/v2"

# ======================================================
# DATE RANGE (LAST 7 DAYS)
# ======================================================
now = datetime.now(timezone.utc)
seven_days_ago = now - timedelta(days=7)

# ======================================================
# MAIN FUNCTION
# ======================================================
def scrape_instagram(username: str):
    # ---------------- START ACTOR ----------------
    run_url = f"{BASE_URL}/acts/{ACTOR_ID}/runs"

    payload = {
        "directUrls": [f"https://www.instagram.com/{username}/"],
        "resultsType": "posts",
        "resultsLimit": MAX_POSTS_TO_FETCH,
        "scrapeDetails": True,
        "scrapeComments": False
    }

    r = requests.post(
        run_url,
        params={"token": APIFY_API_TOKEN},
        json=payload,
        timeout=60
    )
    r.raise_for_status()

    run_id = r.json()["data"]["id"]

    # ---------------- WAIT FOR COMPLETION ----------------
    status_url = f"{BASE_URL}/actor-runs/{run_id}"

    while True:
        status_res = requests.get(
            status_url,
            params={"token": APIFY_API_TOKEN},
            timeout=60
        ).json()

        status = status_res["data"]["status"]

        if status == "SUCCEEDED":
            dataset_id = status_res["data"]["defaultDatasetId"]
            break
        if status in ["FAILED", "ABORTED", "TIMED-OUT"]:
            raise RuntimeError("Instagram scrape failed")

        time.sleep(5)

    # ---------------- FETCH DATASET ----------------
    dataset_url = f"{BASE_URL}/datasets/{dataset_id}/items"

    raw_posts = requests.get(
        dataset_url,
        params={"token": APIFY_API_TOKEN, "clean": "true"},
        timeout=60
    ).json()

    # ---------------- BUILD FINAL ARRAY ----------------
    final_posts = []

    for post in raw_posts:
        ts = post.get("timestamp")
        if not ts:
            continue

        post_time = parser.isoparse(ts)
        if post_time.tzinfo is None:
            post_time = post_time.replace(tzinfo=timezone.utc)

        if post_time < seven_days_ago:
            continue

        final_posts.append({
            "username": username,
            "post_url": post.get("url"),
            "posted_at": post.get("timestamp"),
            "post_type": post.get("type"),  # Image / Video / Sidecar
            "likes": post.get("likesCount"),
            "comments": post.get("commentsCount"),
            "views": post.get("videoViewCount"),
            "caption": post.get("caption"),
            "hashtags": post.get("hashtags", []),
            "media_url": post.get("displayUrl")
        })

    return final_posts


# ======================================================
# DEBUG RUN
# ======================================================
if __name__ == "__main__":
    data = scrape_instagram(INSTAGRAM_USERNAME)
    print(data)
    print(f"\nTotal posts in last 7 days: {len(data)}")
