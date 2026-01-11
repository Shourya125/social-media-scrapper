import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("YOUTUBE_API_KEY")
if not API_KEY:
    raise Exception("YOUTUBE_API_KEY not found in .env file")

BASE_URL = "https://www.googleapis.com/youtube/v3"


# -------------------------------
# Get Channel ID from URL
# -------------------------------
def get_channel_id(channel_url: str) -> str:
    if "/channel/" in channel_url:
        return channel_url.split("/channel/")[1].split("/")[0]

    if "@" in channel_url:
        handle = channel_url.split("@")[1].split("/")[0]
        r = requests.get(
            f"{BASE_URL}/search",
            params={
                "part": "snippet",
                "q": handle,
                "type": "channel",
                "maxResults": 1,
                "key": API_KEY
            }
        ).json()

        if not r.get("items"):
            raise Exception("Channel not found for handle")

        return r["items"][0]["snippet"]["channelId"]

    if "/c/" in channel_url:
        name = channel_url.split("/c/")[1].split("/")[0]
        r = requests.get(
            f"{BASE_URL}/search",
            params={
                "part": "snippet",
                "q": name,
                "type": "channel",
                "maxResults": 1,
                "key": API_KEY
            }
        ).json()

        if not r.get("items"):
            raise Exception("Channel not found for custom URL")

        return r["items"][0]["snippet"]["channelId"]

    raise Exception("Unsupported YouTube channel URL format")


# -------------------------------
# Get video IDs from last 7 days
# -------------------------------
def get_recent_video_ids(channel_id: str):
    published_after = (
        datetime.utcnow() - timedelta(days=7)
    ).isoformat("T") + "Z"

    r = requests.get(
        f"{BASE_URL}/search",
        params={
            "part": "snippet",
            "channelId": channel_id,
            "publishedAfter": published_after,
            "order": "date",
            "type": "video",
            "maxResults": 50,
            "key": API_KEY
        }
    ).json()

    return [
        item["id"]["videoId"]
        for item in r.get("items", [])
        if item["id"]["kind"] == "youtube#video"
    ]


# -------------------------------
# Get stats for videos
# -------------------------------
def get_video_stats(video_ids):
    if not video_ids:
        return []

    r = requests.get(
        f"{BASE_URL}/videos",
        params={
            "part": "statistics,snippet",
            "id": ",".join(video_ids),
            "key": API_KEY
        }
    ).json()

    results = []
    for video in r.get("items", []):
        stats = video.get("statistics", {})
        snippet = video.get("snippet", {})

        results.append({
            "platform": "youtube",
            "post_date": snippet.get("publishedAt"),
            "views": int(stats.get("viewCount", 0)),
            "likes": int(stats.get("likeCount", 0)),
            "comments": int(stats.get("commentCount", 0)),
        })

    return results


# -------------------------------
# PUBLIC FUNCTION
# -------------------------------
def scrape_youtube(channel_url: str):
    channel_id = get_channel_id(channel_url)
    video_ids = get_recent_video_ids(channel_id)
    return get_video_stats(video_ids)
