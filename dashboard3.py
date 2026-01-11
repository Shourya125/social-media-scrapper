import streamlit as st
import pandas as pd

from youtube import scrape_youtube
from facebook_apify1 import scrape_facebook
from instagram_apify1 import scrape_instagram   # ✅ Instagram scraper import
from twitter_scrapingdog1 import scrape_twitter
# ======================================================
# PAGE CONFIG
# ======================================================
st.set_page_config(
    page_title="Social Media Analytics Dashboard",
    layout="wide"
)

st.title("📊 Social Media Analytics Dashboard")

# ➕ Instagram tab added, existing tabs untouched
tab1, tab2, tab3, tab4 = st.tabs([
    "▶️ YouTube Analytics",
    "📘 Facebook Analytics",
    "📸 Instagram Analytics",
    "𝕏 Twitter(X) Analytics"
])

# ======================================================
# YOUTUBE TAB (❌ NOT MODIFIED)
# ======================================================
with tab1:
    st.header("YouTube Channel Analytics")

    channel_url = st.text_input(
        "Enter YouTube Channel URL",
        placeholder="Enter URL",
        key="yt"
    )

    if channel_url:
        with st.spinner("Fetching YouTube data..."):
            data = scrape_youtube(channel_url)

        if not data:
            st.warning("No videos found in the last 7 days.")
        else:
            df = pd.DataFrame(data)
            df["post_date"] = pd.to_datetime(df["post_date"])

            df["engagement_rate"] = (
                (df["likes"] + df["comments"]) /
                df["views"].replace(0, 1) * 100
            ).round(2)

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total Videos", len(df))
            col2.metric("Total Views", int(df["views"].sum()))
            col3.metric("Avg Likes", int(df["likes"].mean()))
            col4.metric("Avg Comments", int(df["comments"].mean()))

            st.divider()

            st.subheader("📈 Views Over Time")
            st.line_chart(
                df.sort_values("post_date")
                  .set_index("post_date")["views"]
            )

            st.subheader("❤️ Engagement Rate (%)")
            st.bar_chart(
                df.sort_values("post_date")
                  .set_index("post_date")["engagement_rate"]
            )

            st.subheader("📋 Video Details")
            st.dataframe(
                df.sort_values("post_date", ascending=False),
                use_container_width=True
            )

# ======================================================
# FACEBOOK TAB (❌ NOT MODIFIED)
# ======================================================
with tab2:
    st.header("Facebook Page Analytics")

    fb_url = st.text_input(
        "Enter Facebook Page URL",
        placeholder="Enter URL",
        key="fb"
    )

    if fb_url:
        with st.spinner("Fetching Facebook posts..."):
            posts = scrape_facebook(fb_url)

        if not posts:
            st.warning("No posts found in the last 7 days.")
        else:
            df = pd.DataFrame(posts)

            df["posted_at"] = pd.to_datetime(df["posted_at"], unit="s")
            df["engagement"] = df["likes"] + df["comments"] + df["shares"]

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total Posts", len(df))
            col2.metric("Total Likes", int(df["likes"].sum()))
            col3.metric("Total Comments", int(df["comments"].sum()))
            col4.metric("Total Shares", int(df["shares"].sum()))

            st.divider()

            st.subheader("📈 Total Engagement Over Time")
            st.line_chart(
                df.sort_values("posted_at")
                  .set_index("posted_at")["engagement"]
            )

            st.subheader("📊 Likes, Comments & Shares Over Time")
            st.line_chart(
                df.sort_values("posted_at")
                  .set_index("posted_at")[["likes", "comments", "shares"]]
            )

            st.subheader("🧩 Engagement Composition")
            engagement_breakdown = (
                df[["likes", "comments", "shares"]]
                .sum()
                .to_frame("count")
            )
            st.bar_chart(engagement_breakdown)

            st.subheader("🔥 Engagement Per Post")
            st.bar_chart(
                df.sort_values("posted_at")
                  .set_index("posted_at")["engagement"]
            )

            st.subheader("🏆 Top 5 Posts by Engagement")
            top_posts = (
                df.sort_values("engagement", ascending=False)
                  .head(5)[[
                      "posted_at", "text", "likes", "comments",
                      "shares", "post_url"
                  ]]
            )
            st.dataframe(top_posts, use_container_width=True)

            st.subheader("⏰ Posting Hour vs Avg Engagement")
            df["hour"] = df["posted_at"].dt.hour
            hourly_engagement = (
                df.groupby("hour")["engagement"]
                  .mean()
                  .reset_index()
                  .set_index("hour")
            )
            st.bar_chart(hourly_engagement)

            st.subheader("✍️ Post Length vs Engagement")
            df["text_length"] = df["text"].fillna("").str.len()
            st.scatter_chart(
                df[["text_length", "engagement"]]
                  .set_index("text_length")
            )

            st.subheader("📅 Posts Per Day")
            daily_posts = (
                df.groupby(df["posted_at"].dt.date)
                  .size()
                  .to_frame("posts")
            )
            st.bar_chart(daily_posts)

            st.subheader("📋 All Facebook Posts")
            st.dataframe(
                df.sort_values("posted_at", ascending=False)[[
                    "posted_at", "text", "likes",
                    "comments", "shares", "post_url"
                ]],
                use_container_width=True
            )

# ======================================================
# INSTAGRAM TAB (✅ NEW – calls instagram_apify.py)
# ======================================================
with tab3:
    st.header("Instagram Profile Analytics")

    ig_username = st.text_input(
        "Enter Instagram Username",
        placeholder="Enter username",
        key="ig"
    )

    if ig_username:
        with st.spinner("Fetching Instagram posts..."):
            posts = scrape_instagram(ig_username)

        if not posts:
            st.warning("No posts found in the last 7 days.")
        else:
            df = pd.DataFrame(posts)
            df["posted_at"] = pd.to_datetime(df["posted_at"])

            df["engagement"] = df["likes"] + df["comments"]

            # ---------------- KPIs ----------------
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total Posts", len(df))
            col2.metric("Total Likes", int(df["likes"].sum()))
            col3.metric("Total Comments", int(df["comments"].sum()))
            col4.metric("Avg Engagement", int(df["engagement"].mean()))

            st.divider()

            # ---------------- Charts ----------------
            st.subheader("📈 Engagement Over Time")
            st.line_chart(
                df.sort_values("posted_at")
                  .set_index("posted_at")["engagement"]
            )

            st.subheader("❤️ Likes vs Comments")
            st.line_chart(
                df.sort_values("posted_at")
                  .set_index("posted_at")[["likes", "comments"]]
            )

            st.subheader("🎥 Video Views")
            if df["views"].notna().any():
                st.bar_chart(
                    df.dropna(subset=["views"])
                      .sort_values("posted_at")
                      .set_index("posted_at")["views"]
                )

            st.subheader("🏆 Top 5 Posts by Engagement")
            top_posts = (
                df.sort_values("engagement", ascending=False)
                  .head(5)[[
                      "posted_at", "post_type",
                      "likes", "comments",
                      "engagement", "post_url"
                  ]]
            )
            st.dataframe(top_posts, use_container_width=True)

            st.subheader("📋 All Instagram Posts")
            st.dataframe(
                df.sort_values("posted_at", ascending=False),
                use_container_width=True
            )

# ======================================================
# TWITTER (X) TAB (✅ ADDED – does NOT modify existing tabs)
# ======================================================

with tab4:
    st.header("𝕏 Twitter (X) Profile Analytics")

    twitter_username = st.text_input(
        "Enter Twitter (X) Username",
        placeholder="Enter username",
        key="tw"
    )

    if twitter_username:
        with st.spinner("Fetching Twitter posts..."):
            posts = scrape_twitter(twitter_username)

        if not posts:
            st.warning("No tweets found in the last 7 days.")
        else:
            df = pd.DataFrame(posts)

            # ---------------- Data Prep ----------------
            df["created_at"] = pd.to_datetime(df["created_at"])
            df["engagement"] = (
                df["likes"] +
                df["replies"] +
                df["retweets"] +
                df["quotes"]
            )

            df["engagement_rate"] = (
                df["engagement"] /
                df["views"].replace(0, 1) * 100
            ).round(2)

            # ---------------- KPIs ----------------
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total Tweets", len(df))
            col2.metric("Total Views", int(df["views"].sum()))
            col3.metric("Avg Likes", int(df["likes"].mean()))
            col4.metric(
                "Avg Engagement Rate (%)",
                round(df["engagement_rate"].mean(), 2)
            )

            st.divider()

            # ---------------- Charts ----------------
            st.subheader("📈 Views Over Time")
            st.line_chart(
                df.sort_values("created_at")
                  .set_index("created_at")["views"]
            )

            st.subheader("❤️ Engagement Over Time")
            st.line_chart(
                df.sort_values("created_at")
                  .set_index("created_at")["engagement"]
            )

            st.subheader("📊 Likes, Replies & Retweets")
            st.line_chart(
                df.sort_values("created_at")
                  .set_index("created_at")[[
                      "likes", "replies", "retweets"
                  ]]
            )

            st.subheader("🏆 Top 5 Tweets by Engagement")
            top_posts = (
                df.sort_values("engagement", ascending=False)
                  .head(5)[[
                      "created_at", "text",
                      "views", "likes",
                      "replies", "retweets",
                      "quotes", "bookmarks",
                      "engagement", "url"
                  ]]
            )
            st.dataframe(top_posts, use_container_width=True)

            st.subheader("📋 All Tweets (Last 7 Days)")
            st.dataframe(
                df.sort_values("created_at", ascending=False)[[
                    "created_at", "text",
                    "views", "likes",
                    "replies", "retweets",
                    "quotes", "bookmarks",
                    "engagement_rate", "url"
                ]],
                use_container_width=True
            )
