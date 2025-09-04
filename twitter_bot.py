# twitter_bot.py — modernized learning bot
# - Loads creds from .env
# - Searches v2 for KEYWORDS (with auto-fallback across app-only/user buckets)
# - Prints matches
# - (Optional) replies to first match
# - Remembers newest tweet via since_id.json to avoid duplicates

import os
import sys
import json
import tweepy
from dotenv import load_dotenv, find_dotenv

# ---------- .env loading ----------
env_path = find_dotenv(usecwd=True) or os.path.join(os.path.dirname(__file__), ".env")
loaded = load_dotenv(env_path, override=True)
print(f">> .env path: {env_path}")
print(f">> .env loaded: {loaded}")

# ---------- secrets ----------
API_KEY = os.getenv("API_KEY")
API_SECRET = os.getenv("API_SECRET")
ACCESS_TOKEN = os.getenv("ACCESS_TOKEN")
ACCESS_SECRET = os.getenv("ACCESS_SECRET")
BEARER_TOKEN = os.getenv("BEARER_TOKEN")

def mask(v: str | None) -> str:
    if not v:
        return "MISSING"
    return f"{v[:4]}…({len(v)} chars)"

print(">> API_KEY:", mask(API_KEY))
print(">> API_SECRET:", mask(API_SECRET))
print(">> ACCESS_TOKEN:", mask(ACCESS_TOKEN))
print(">> ACCESS_SECRET:", mask(ACCESS_SECRET))
print(">> BEARER_TOKEN:", mask(BEARER_TOKEN))

missing = [n for n, v in [
    ("API_KEY", API_KEY),
    ("API_SECRET", API_SECRET),
    ("ACCESS_TOKEN", ACCESS_TOKEN),
    ("ACCESS_SECRET", ACCESS_SECRET),
] if not v]
if missing:
    sys.exit("STOP: Missing env vars -> " + ", ".join(missing))

# ---------- since_id helpers ----------
SINCE_FILE = "since_id.json"

def load_since_id():
    try:
        with open(SINCE_FILE, "r", encoding="utf-8") as f:
            return json.load(f).get("since_id")
    except Exception:
        return None

def save_since_id(since_id: str):
    with open(SINCE_FILE, "w", encoding="utf-8") as f:
        json.dump({"since_id": since_id}, f)

# ---------- build clients ----------
# User client (identity + posting/replies)
client = tweepy.Client(
    bearer_token=BEARER_TOKEN,
    consumer_key=API_KEY,
    consumer_secret=API_SECRET,
    access_token=ACCESS_TOKEN,
    access_token_secret=ACCESS_SECRET,
    wait_on_rate_limit=False  # fail fast
)

# App-only client (search-only, separate quota)
search_client = tweepy.Client(
    bearer_token=BEARER_TOKEN,
    wait_on_rate_limit=False
)

# ---------- identity ----------
me = client.get_me(user_fields=["username", "name"])
print(f"Hello from @{me.data.username} ({me.data.name})")

# ---------- config ----------
KEYWORDS = ["2hollis", "nettspend", "kmoe"]
DO_REPLY = True
REPLY_MESSAGE = "holy pog"

# ---------- search with auto-fallback ----------
def search_with_fallback(api_app_only, api_user, query, since_id):
    for label, api in [("app-only", api_app_only), ("user", api_user)]:
        try:
            resp = api.search_recent_tweets(
                query=query,
                max_results=10,  # v2 requires 10–100
                expansions=["author_id"],
                tweet_fields=["author_id", "created_at", "public_metrics"],
                user_fields=["username"],
                since_id=since_id
            )
            print(f"Search succeeded via {label} client.")
            return resp
        except tweepy.TooManyRequests:
            print(f"Rate limit via {label} client; trying the other…")
        except tweepy.TweepyException as e:
            print(f"Search error via {label} client:", e)
    print("Both search buckets are rate-limited right now. Try again later.")
    raise SystemExit(0)

query = "(" + " OR ".join(KEYWORDS) + ") lang:en -is:retweet"
since_id = load_since_id()
resp = search_with_fallback(search_client, client, query, since_id)

users = {u.id: u for u in (resp.includes.get("users") or [])}
tweets = resp.data or []

if not tweets:
    print("No matches found.")
else:
    print("\nMatches:")
    for t in tweets:
        u = users.get(t.author_id)
        handle = f"@{u.username}" if u else "(unknown)"
        preview = t.text.replace("\n", " ")[:100]
        print(f"- {t.id} | {handle} | {preview}")

    # checkpoint: next run only fetches newer tweets
    newest_id = max(int(t.id) for t in tweets)
    save_since_id(str(newest_id))

# ---------- optional reply ----------
if DO_REPLY and tweets:
    first = tweets[0]
    author = users.get(first.author_id)
    handle = f"@{author.username}" if author else ""
    try:
        r = client.create_tweet(
            text=f"{handle} {REPLY_MESSAGE}",
            in_reply_to_tweet_id=first.id
        )
        print(f"\n✅ Replied to {handle}. New reply ID: {r.data.get('id')}")
    except tweepy.Forbidden as e:
        print("\n❌ Forbidden: tweet may restrict replies or app lacks write.")
        print(e)
    except tweepy.TweepyException as e:
        print("\n❌ Reply error:", e)
