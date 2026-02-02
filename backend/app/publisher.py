from .twitter_client import get_twitter_client
from tweepy.errors import TweepyException, TooManyRequests
import time
import httpx
from .config import settings

def send_to_slack(tweet_text: str, tweet_id: str = None):
    """
    Send tweet content to Slack webhook.
    """
    if not settings.SLACK_WEBHOOK_URL:
        print("⚠️ No Slack webhook URL configured")
        return
    
    try:
        # Format message for Slack
        if tweet_id and tweet_id != "quota_exhausted_id":
            message = f"🐦 New Tweet Posted!\n\n{tweet_text}\n\n🔗 https://twitter.com/user/status/{tweet_id}"
        else:
            message = f"🐦 Tweet Generated (Twitter posting disabled)!\n\n{tweet_text}"
        
        payload = {"text": message}
        
        response = httpx.post(
            settings.SLACK_WEBHOOK_URL,
            json=payload,
            timeout=10
        )
        
        if response.status_code == 200:
            print("✅ Slack notification sent successfully")
        else:
            print(f"⚠️ Slack notification failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Failed to send Slack notification: {e}")


def publish_to_twitter(text: str) -> str:
    """
    Publish a tweet to Twitter using API v2.
    Returns the tweet ID as a string.
    Automatically retries on rate limits.
    """
    max_retries = 3
    retry_delay = 60  # Start with 60 seconds
    
    # TWITTER POSTING COMMENTED OUT - QUOTA EXHAUSTED
    # Uncomment the section below when quota is restored
    
    print(f"📝 Tweet content generated: {text}")
    print("🚫 Twitter posting disabled (quota exhausted)")
    
    # Send to Slack regardless
    send_to_slack(text, "quota_exhausted_id")
    
    # # Return a mock ID for now
    # return "quota_exhausted_id"
    
    # Check for DRY_RUN mode to save API quota
    if settings.DRY_RUN.lower() == "true":
        print(f"🧪 DRY RUN: Tweet would be posted: {text}")
        send_to_slack(text, "dry_run_id_12345")
        return "dry_run_id_12345"
    
    for attempt in range(max_retries):
        try:
            client = get_twitter_client()
            response = client.create_tweet(text=text)
            tweet_id = response.data['id']
            print(f"✅ Tweet posted successfully! Tweet ID: {tweet_id}")
            print(f"🔗 View at: https://twitter.com/user/status/{tweet_id}")
            
            # Send to Slack
            send_to_slack(text, str(tweet_id))
            
            return str(tweet_id)
            
        except TooManyRequests as e:
            if attempt < max_retries - 1:
                wait_time = retry_delay * (2 ** attempt)  # Exponential backoff
                print(f"⏳ Rate limit hit. Waiting {wait_time} seconds before retry {attempt + 2}/{max_retries}...")
                time.sleep(wait_time)
            else:
                print(f"❌ Rate limit exceeded after {max_retries} attempts")
                raise
                
        except TweepyException as e:
            error_msg = str(e)
            print(f"❌ Twitter API Error: {error_msg}")
            
            # Provide helpful debugging info
            if "403" in error_msg:
                if "duplicate" in error_msg.lower():
                    print("💡 Tip: Twitter blocked duplicate content. Try different text.")
                elif "not permitted" in error_msg.lower():
                    print("💡 Tip: Check your app permissions are 'Read and Write' and regenerate tokens.")
                else:
                    print("💡 Tip: This might be a rate limit or permissions issue.")
            
            raise  # Re-raise to let Celery handle the error
