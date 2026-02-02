import feedparser
import redis
from .config import settings
from .blog_extractor import extract_blog_from_url
from .tasks import generate_assets

# Redis client
redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

PROCESSED_SET = "processed_blog_urls"


def check_rss_feed(feed_url: str):
    """
    Fetch RSS feed, detect new blog URLs.
    Strategy: Tweet ONLY the latest new post, mark others as processed to save quota.
    """
    feed = feedparser.parse(feed_url)
    
    new_entries = []
    
    # 1. Identify all new entries first
    for entry in feed.entries:
        url = entry.get("link")
        if not url:
            continue
            
        if not redis_client.sismember(PROCESSED_SET, url):
            new_entries.append(entry)
    
    if not new_entries:
        print("✅ No new blogs found.")
        return

    print(f"🔍 Found {len(new_entries)} new blogs. Processing only the latest one.")

    # 2. Process ONLY the latest one (index 0)
    latest_entry = new_entries[0]
    latest_url = latest_entry.get("link")
    
    try:
        print(f"🚀 Processing latest blog: {latest_url}")
        extracted = extract_blog_from_url(latest_url)
        
        if extracted["content"]:
            generate_assets.delay(
                blog_text=extracted["content"],
                blog_url=latest_url
            )
            print(f"✅ Queued tweet for: {latest_url}")
            
    except Exception as e:
        print(f"❌ Failed processing {latest_url}: {e}")

    # 3. Mark ALL new entries as processed (so we don't tweet old stuff later)
    for entry in new_entries:
        url = entry.get("link")
        redis_client.sadd(PROCESSED_SET, url)
        
    print(f"🗑️ Marked {len(new_entries)} items as processed to clear backlog.")
