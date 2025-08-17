import tweepy
import os

# Your API (Consumer) credentials
CONSUMER_KEY = os.getenv('TWITTER_API_KEY')
CONSUMER_SECRET = os.getenv('TWITTER_API_SECRET')

# Set up OAuth handler for user context
oauth = tweepy.OAuth1UserHandler(
    CONSUMER_KEY, CONSUMER_SECRET,
    callback="oob"  # For PIN-based auth
)

# Get authorization URL
auth_url = oauth.get_authorization_url()
print("Step 1: Visit this URL while logged in as your bot account (@Chokireply):")
print(auth_url)
print("\nStep 2: Authorize the app, then copy the PIN code shown.")

# Get PIN from user
pin = input("Enter the PIN: ").strip()

# Get access token
access_token, access_token_secret = oauth.get_access_token(pin)

print("\nYour new Access Token:")
print(access_token)
print("\nYour new Access Token Secret:")
print(access_token_secret)
print("\nUpdate these in your environment variables and rerun the bot!")
