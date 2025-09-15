# Reddit Post Scraper
"""
Scrapes career-related posts from Reddit using PRAW API.
Stores raw data in MongoDB for further processing.
"""
import praw
import pandas as pd
from dotenv import load_dotenv
import os
from tqdm import tqdm
from database import MongoDBHandler
from datetime import datetime

load_dotenv()

# Reddit API credentials
CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
CLIENT_SECRET = os.getenv("REDDIT_SECRET")
USERNAME = os.getenv("REDDIT_USERNAME")
PASSWORD = os.getenv("REDDIT_PASSWORD")
USER_AGENT = os.getenv("REDDIT_USER_AGENT")

reddit = praw.Reddit(
    client_id=CLIENT_ID,
    client_secret=CLIENT_SECRET,
    username=USERNAME,
    password=PASSWORD,
    user_agent=USER_AGENT
)

def fetch_posts(subreddit="cscareerquestions", limit=60):
    """
    Fetch posts from specified subreddit and save to MongoDB.
    
    Args:
        subreddit (str): Name of subreddit to scrape
        limit (int): Maximum number of posts to fetch
        
    Returns:
        pandas.DataFrame: Scraped post data
    """
    posts = []
    batch_id = datetime.now().isoformat()
    
    print(f"Scraping {limit} posts from r/{subreddit}...")
    
    for submission in tqdm(reddit.subreddit(subreddit).hot(limit=limit)):
        posts.append({
            "id": submission.id,
            "title": submission.title,
            "selftext": submission.selftext,
            "score": submission.score,
            "url": submission.url,
            "created_utc": submission.created_utc,
            "subreddit": subreddit
        })
    
    df = pd.DataFrame(posts)
    
    # Save to MongoDB
    try:
        db_handler = MongoDBHandler()
        saved_count = db_handler.save_dataframe(df, "raw_posts", batch_id)
        db_handler.close()
        return df
    except Exception as e:
        print(f"Failed to save to MongoDB: {str(e)}")
        raise

if __name__ == "__main__":
    df = fetch_posts(limit=60)
    print(f"Scraping completed: {len(df)} posts")