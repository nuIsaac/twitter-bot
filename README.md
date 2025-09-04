# Twitter Bot (Learning Project)

This is a small Twitter/X bot I built as a learning project.  
I started by following [Marco Bonzanini’s 2015 Tweepy tutorial](https://marcobonzanini.com/2015/03/02/mining-twitter-data-with-python-part-1/) (which used Tweepy v1.1 and the Twitter API v1.1), and then modernized it to work with Tweepy v4 and the Twitter API v2.

---

## What the bot does

- Authentication: Loads credentials from a `.env` file (never committed to GitHub).  
- Identity check: Prints the authenticated account’s username to verify login.  
- Search tweets: Uses `search_recent_tweets` (v2) to find recent tweets matching keywords.  
- Display results: Prints tweet IDs, authors, and previews of matching tweets.  
- Reply (optional): If enabled, automatically replies to the first match with a configurable message.  
- Avoids duplicate replies: Uses a `since_id.json` checkpoint to only fetch new tweets on each run.  
- Rate-limit aware: Falls back between app-only auth and user auth when one bucket is exhausted.

---

## Setup

Requirements:  
pip install tweepy python-dotenv  

Environment variables:  
Create a `.env` file (not committed to GitHub) based on the provided `.env.example`:

API_KEY=your_api_key_here  
API_SECRET=your_api_secret_here  
ACCESS_TOKEN=your_access_token_here  
ACCESS_SECRET=your_access_secret_here  
BEARER_TOKEN=your_bearer_token_here  

You can find these in the Twitter Developer Portal.

Run the bot:  
python twitter_bot.py  

---

## Config

Inside `twitter_bot.py`, you can configure:

- KEYWORDS = ["2hollis", "nettspend", "kmoe"] → the search terms  
- DO_REPLY = True/False → whether to reply or not  
- REPLY_MESSAGE = "holy pog" → the reply text  
- USE_APP_ONLY_FOR_SEARCH = True/False → toggle between app-only quota vs. user quota for searches  

---

## Learning Outcomes

This project demonstrates:

- Modernization: Taking an outdated tutorial and upgrading it for API v2 / Tweepy v4.  
- Engineering practices: Secure credential management with `.env` + `.gitignore`, rate-limit handling and fallback between auth modes, avoiding duplicate replies with `since_id` checkpointing.  
- Practical Python skills: Working with real APIs, error handling, environment management.  

---

## Future Improvements

- Smarter filters (skip replying to yourself, protected accounts, or tweets with links).  
- Continuous run loop with backoff and sleep.  
- Containerize with Docker for easy deployment.  
- Extend with more advanced automation tasks (e.g., sentiment analysis, scheduled posts).  

---

## Disclaimer

This bot is for learning purposes only.  
If you run it, you must follow Twitter/X’s Automation Rules.
