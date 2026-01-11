import requests
from datetime import datetime, timedelta
from dateutil import parser
from dotenv import load_dotenv
import os

load_dotenv()

API_KEY = os.getenv("SCRAPINGDOG_API_KEY")
BASE_URL = "https://api.scrapingdog.com/x"


def scrape_twitter(username: str):
    """
    Returns list of tweets from last 7 days in the exact format required
    """

    # -------------------------
    # DATE RANGE
    # -------------------------
    start_date = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d")
    end_date = datetime.utcnow().strftime("%Y-%m-%d")

    # -------------------------
    # STEP 1: PROFILE → POST URLS
    # -------------------------
    urls_resp = requests.get(
        f"{BASE_URL}/posts_urls",
        params={
            "api_key": API_KEY,
            "profileId": username,
            "start_date": start_date,
            "end_date": end_date
        },
        timeout=30
    )

    if urls_resp.status_code != 200:
        return []

    post_urls = urls_resp.json().get("urls", [])
    posts_last_7_days = []

    # -------------------------
    # STEP 2: FETCH POST DATA
    # -------------------------
    for url in post_urls:
        tweet_id = url.split("/")[-1]

        post_resp = requests.get(
            f"{BASE_URL}/post",
            params={
                "api_key": API_KEY,
                "tweetId": tweet_id,
                "parsed": "true"
            },
            timeout=30
        )

        if post_resp.status_code != 200:
            continue

        post = post_resp.json()

        posts_last_7_days.append({
            "post_id": post["tweet_id"],
            "text": post["tweet"],
            "created_at": post["created_at"],
            "views": post["views"],
            "likes": post["likes"],
            "replies": post["reply"],
            "retweets": post["retweets"],
            "quotes": post["quotes"],
            "bookmarks": post["bookmarks"],
            "url": post["post_url"],
            "user": {
                "username": post["user"]["profile_handle"],
                "followers": post["user"]["followers_count"],
                "verified": post["user"]["is_blue_verified"]
            }
        })

    return posts_last_7_days
