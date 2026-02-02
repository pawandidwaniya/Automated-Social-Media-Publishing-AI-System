from .config import settings
from .twitter_client import get_twitter_client, get_bot_user_id
from .tasks import generate_reply
import redis

# Redis client
redis_client = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)

PROCESSED_MENTIONS_SET = "processed_mentions_ids"

def check_mentions():
    """
    Fetch mentions of the bot, skip processed ones,
    and trigger reply generation for new ones.
    """
    client = get_twitter_client()
    
    # 1. Get Bot ID
    bot_id = get_bot_user_id(client)
    if not bot_id:
        print("❌ Could not verify Bot ID. Skipping checks.")
        return

    print(f"🔍 Checking mentions for Bot ID: {bot_id}...")

    # 2. Fetch Mentions
    try:
        response = client.get_users_mentions(id=bot_id, max_results=10, tweet_fields=["created_at", "author_id"])
        
        if not response.data:
            print("✅ No new mentions found.")
            return

        print(f"📩 Found {len(response.data)} mentions.")

        # 3. Process New Mentions
        for tweet in response.data:
            tweet_id = str(tweet.id)
            text = tweet.text
            
            # Skip if already processed
            if redis_client.sismember(PROCESSED_MENTIONS_SET, tweet_id):
                continue
            
            print(f"🆕 NEW Mention found: {text[:50]}...")

            # Queue Reply Task
            generate_reply.delay(
                user_text=text,
                tweet_id=tweet_id,
                author_id=str(tweet.author_id)
            )

            # Mark as processed immediately to prevent loops
            redis_client.sadd(PROCESSED_MENTIONS_SET, tweet_id)

    except Exception as e:
        print(f"❌ Failed to fetch mentions: {e}")
