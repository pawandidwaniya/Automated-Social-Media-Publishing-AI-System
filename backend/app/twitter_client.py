import tweepy
from .config import settings

def get_twitter_client():
    """
    Returns a Twitter API v2 client.
    Free tier supports v2 endpoints for posting tweets.
    """
    client = tweepy.Client(
        consumer_key=settings.TWITTER_API_KEY,
        consumer_secret=settings.TWITTER_API_SECRET,
        access_token=settings.TWITTER_ACCESS_TOKEN,
        access_token_secret=settings.TWITTER_ACCESS_TOKEN_SECRET,
    )
    return client

def get_bot_user_id(client=None):
    """
    Fetch the authenticated bot's User ID.
    Required for checking mentions.
    """
    if not client:
        client = get_twitter_client()
    
    try:
        user = client.get_me()
        if user.data:
            return user.data.id
    except Exception as e:
        print(f"❌ Failed to fetch bot user ID: {e}")
        return None
    return None
