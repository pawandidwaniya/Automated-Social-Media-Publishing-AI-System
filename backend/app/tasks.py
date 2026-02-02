from celery import Celery
from .config import settings
from .llm import generate_text
from .publisher import publish_to_twitter

celery = Celery("worker", broker=settings.REDIS_URL, backend=settings.REDIS_URL)

celery.conf.beat_schedule = {
    "run-rss-monitor-every-15-mins": {
        "task": "app.tasks.run_rss_monitor",
        "schedule": 900.0,  # 15 minutes
    },
    # "check-mentions-every-30-seconds": {
    #     "task": "app.tasks.process_mentions",
    #     "schedule": 30.0,
    # },
}

MAX_TWEET_LENGTH = 280
# Your blog's RSS feed URL
RSS_FEED_URL = "https://yugensys.com/feed/"


def enforce_tweet_length(text: str, url: str = "") -> str:
    """
    Ensures final tweet (including URL) never exceeds 280 chars.
    Trims at sentence boundaries when possible.
    """
    text = text.strip()

    if not url:
        return text[:MAX_TWEET_LENGTH]

    # Reserve space for URL + spacing
    reserved = len(url) + 2  # "\n\n"
    max_text_len = MAX_TWEET_LENGTH - reserved

    if len(text) > max_text_len:
        trimmed = text[: max_text_len - 5]
        if "." in trimmed:
            trimmed = trimmed.rsplit(".", 1)[0] + "."
        text = trimmed

    return f"{text}\n\n{url}"


@celery.task
def generate_assets(blog_text: str, blog_url: str = ""):
    """
    Generates a high-quality Twitter/X post from blog content
    and publishes it automatically.
    """

    prompt = f"""
You are an experienced X (Twitter) creator who writes high-engagement technical posts.

Task:
From the blog content below, internally identify 3 strong technical angles that would resonate with engineers.
Choose ONE angle and write ONE tweet (220–260 characters).

Rules:
- Start with a strong hook
- Sound like a real engineer, not marketing
- No emojis
- No hashtags
- Short sentences
- Clear takeaway at the end
- Do NOT explain your reasoning
- Do NOT list the angles

Return ONLY the tweet text.

Blog content (source material, not all parts are relevant):
{blog_text}
""".strip()
#     prompt = f"""
# You are a Twitter/X content strategist writing for technical founders and AI engineers.

# Write ONE Twitter post based on the blog content below.

# STRUCTURE REQUIREMENTS (MANDATORY):
# - Write a compelling, engaging post
# - Use a conversational and interactive tone
# - Include 2-3 relevant emojis
# - Include 2-3 relevant hashtags at the end

# STYLE RULES:
# - Professional but conversational
# - Opinionated and thought-provoking
# - Use emojis to break up text 🚀
# - Ask a question to spark debate
# - No "In this blog post..." (jump straight into value)

# IMPORTANT:
# - Do NOT summarize the blog
# - Do NOT compress everything into one sentence
# - Write like a senior AI infrastructure engineer talking to peers

# Blog content:
# {blog_text}

# Output ONLY the tweet text.
# """.strip()

    # ---- Generate tweet from LLM ----
    tweet_text = generate_text(prompt).strip()

    # Remove URL if model added it internally
    if blog_url:
        tweet_text = tweet_text.replace(blog_url, "").strip()

    # ---- DEBUG: Print Raw Content ----
    # print(prompt)
    print(f"📝 RAW LLM Output ({len(tweet_text)} chars):")
    print(tweet_text)
    print("-----------------------------------")

    # ---- Enforce safe length INCLUDING URL ----
    tweet_text = enforce_tweet_length(tweet_text, blog_url)

    # ---- Debug logging ----
    print(f"📝 Final tweet ({len(tweet_text)} chars):")
    print("-----")
    print(tweet_text)
    print("-----")

    # ---- Publish (single attempt, no retry) ----
    # ---- Publish (single attempt, no retry) ----
    tweet_id = publish_to_twitter(tweet_text)
    
    if tweet_id:
        print(f"✅ Tweet posted successfully. Tweet ID: {tweet_id}")
    else:
        print("🚫 Tweet NOT posted (rate-limited or rejected).")
    
    # Mock ID for debugging since we disabled posting
    # tweet_id = "debug-mode-no-id"

    # Return result for polling API
    return {
        "tweet_id": tweet_id,
        "content": tweet_text,
        "blog_url": blog_url
    }


@celery.task(name="app.tasks.run_rss_monitor")
def run_rss_monitor():
    """
    Scheduled task to check RSS feed for new blog posts.
    Runs every 15 minutes via Celery Beat.
    """
    from .rss_monitor import check_rss_feed
    
    # Use the global RSS_FEED_URL defined at the top of the file
    # or define it here if preferred. Let's use the one we set globally.
    # RSS_FEED_URL = "https://yugensys.com/feed/"
    
    print(f"🔍 Checking RSS feed: {RSS_FEED_URL}")
    check_rss_feed(RSS_FEED_URL)
    print("✅ RSS check complete")


@celery.task
def generate_reply(user_text: str, tweet_id: str, author_id: str):
    """
    Generate an AI reply to a user mention and post it.
    """
    try:
        prompt = f"""
You are a friendly and helpful AI Engineer.
Someone just mentioned you on Twitter/X.

User said: "{user_text}"

Task: Write a reply (max 200 chars).
- Be helpful and professional.
- If they ask a question, answer briefly.
- If they share feedback, thank them.
- Use 1 relevant emoji.
- Do not use hashtags.

Reply text only.
""".strip()
        
        # 1. Generate text
        reply_text = generate_text(prompt).strip()
        
        print(f"💬 Generated Reply for {tweet_id}: {reply_text}")
        
        # 2. Post Reply (using proper reply_to_tweet_id param if your client supports it)
        # For simplicity, we call client directly here for precise reply control.
        
        from .twitter_client import get_twitter_client
        client = get_twitter_client()
        
        # Check DRY RUN from settings
        from .config import settings
        if settings.DRY_RUN.lower() == "true":
             print(f"🧪 DRY RUN REPLY: Would reply to {tweet_id} with: {reply_text}")
             return

        # Actual Post
        response = client.create_tweet(text=reply_text, in_reply_to_tweet_id=tweet_id)
        new_tweet_id = None
        if response.data:
            new_tweet_id = response.data['id']
            print(f"✅ Replied to {tweet_id}! New ID: {new_tweet_id}")
        
        return {
            "reply_text": reply_text,
            "reply_tweet_id": new_tweet_id,
            "original_tweet_id": tweet_id
        }
            
    except Exception as e:
        print(f"❌ Failed to generate/post reply: {e}")
        return {"error": str(e)}


@celery.task(name="app.tasks.process_mentions")
def process_mentions():
    """
    Scheduled task to check for new mentions.
    Runs via Celery Beat.
    """
    from .reply_monitor import check_mentions
    check_mentions()
