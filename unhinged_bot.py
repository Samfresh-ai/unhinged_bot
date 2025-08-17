import tweepy
import requests
import time
import os

# Twitter API credentials
CONSUMER_KEY = os.getenv('TWITTER_API_KEY')
CONSUMER_SECRET = os.getenv('TWITTER_API_SECRET')
ACCESS_TOKEN = os.getenv('TWITTER_ACCESS_TOKEN')
ACCESS_TOKEN_SECRET = os.getenv('TWITTER_ACCESS_TOKEN_SECRET')

# Fireworks API key
FIREWORKS_API_KEY = os.getenv('FIREWORKS_API_KEY')

# Your bot's Twitter handle
BOT_HANDLE = '@Chokireply'

# Dobby model name
MODEL_NAME = 'accounts/sentientfoundation-serverless/models/dobby-mini-unhinged-plus-llama-3-1-8b'

# Fireworks API endpoint
FIREWORKS_URL = 'https://api.fireworks.ai/inference/v1/chat/completions'

# Function to get a reply from Dobby
def generate_reply(prompt):
    headers = {
        'Authorization': f'Bearer {FIREWORKS_API_KEY}',
        'Content-Type': 'application/json'
    }
    payload = {
        'model': MODEL_NAME,
        'messages': [{'role': 'user', 'content': prompt}],
        'max_tokens': 150,  # Keep replies short
        'temperature': 0.7  # Makes it creative but not too wild
    }
    response = requests.post(FIREWORKS_URL, json=payload, headers=headers)
    if response.status_code == 200:
        return response.json()['choices'][0]['message']['content'].strip()
    else:
        print(f"Error: {response.status_code} - {response.text}")
        return None

# Main bot logic
def main():
    # Create the Tweepy client
    client = tweepy.Client(
        consumer_key=CONSUMER_KEY,
        consumer_secret=CONSUMER_SECRET,
        access_token=ACCESS_TOKEN,
        access_token_secret=ACCESS_TOKEN_SECRET
    )

    # Get your bot's user ID
    me = client.get_me().data
    my_user_id = me.id

    # Start with no last mention ID
    last_mention_id = None

    print("Bot started! Polling for mentions every 15 seconds...")

    while True:
        try:
            # Fetch recent mentions (up to 10 at a time)
            mentions = client.get_users_mentions(
                my_user_id,
                since_id=last_mention_id,
                max_results=10,
                tweet_fields=['author_id']
            )

            if mentions.data:
                # Update last_mention_id to the newest one
                last_mention_id = max(tweet.id for tweet in mentions.data)

                # Process each mention in reverse (oldest first)
                for tweet in reversed(mentions.data):
                    # Skip if it's from yourself
                    if tweet.author_id == my_user_id:
                        continue

                    tweet_text = tweet.text
                    tweet_id = tweet.id
                    prompt = f"Reply to this tweet in a witty and slightly edgy manner: {tweet_text}"
                    reply_text = generate_reply(prompt)
                    if reply_text:
                        try:
                            client.create_tweet(
                                text=reply_text,
                                in_reply_to_tweet_id=tweet_id
                            )
                            print(f"Replied to tweet {tweet_id}")
                        except tweepy.TweepyException as e:
                            print(f"Error posting reply: {e}")

            # Wait before next poll (15 seconds; adjust if needed, but don't go too low to avoid rate limits)
            time.sleep(15)

        except tweepy.TweepyException as e:
            print(f"Error during polling: {e}")
            time.sleep(60)  # Longer wait on error

if __name__ == '__main__':
    main()
