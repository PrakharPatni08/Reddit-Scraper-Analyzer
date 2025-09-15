# Data cleaning pipeline
"""
Cleans and preprocesses raw Reddit post data.
Removes duplicates, normalizes text, and filters low-quality content.
"""
import pandas as pd
import regex as re
from fuzzywuzzy import fuzz
from database import MongoDBHandler
from datetime import datetime

def clean_text(text):
    """
    Clean and normalize text content.
    
    Args:
        text: Raw text input
        
    Returns:
        str: Cleaned and normalized text
    """
    if not isinstance(text, str):
        return ""
    
    # Handle unicode characters
    text = text.encode("utf-8", "ignore").decode()
    # Normalize whitespace
    text = re.sub(r"\s+", " ", text).strip()
    return text

def remove_near_duplicates(df, threshold=90):
    """
    Remove posts with similar titles using fuzzy matching.
    
    Args:
        df (DataFrame): Input data
        threshold (int): Similarity threshold (0-100)
        
    Returns:
        DataFrame: Data with duplicates removed
    """
    seen = []
    drop_indices = set()
    
    print("Checking for near-duplicate posts...")
    for i, title in enumerate(df["title"]):
        for j in seen:
            if fuzz.ratio(title, df.loc[j, "title"]) > threshold:
                drop_indices.add(i)
                break
        seen.append(i)
    
    print(f"Found {len(drop_indices)} near-duplicate posts to remove")
    return df.drop(drop_indices)

def clean_dataset():
    """
    Clean raw posts and save to cleaned collection.
    
    Returns:
        pandas.DataFrame: Cleaned post data
    """
    print("Starting data cleaning process...")
    
    try:
        db_handler = MongoDBHandler()
        df = db_handler.load_dataframe("raw_posts")
        
        if df.empty:
            print("No raw data found in database")
            db_handler.close()
            return pd.DataFrame()
            
        print(f"Loaded {len(df)} posts from raw_posts collection")
        
    except Exception as e:
        print(f"Failed to load data: {str(e)}")
        raise

    # Remove empty posts
    initial_count = len(df)
    df = df.dropna(subset=["title", "selftext"], how="all")
    print(f"Removed {initial_count - len(df)} posts with empty content")

    # Clean text fields
    df["title"] = df["title"].apply(clean_text)
    df["selftext"] = df["selftext"].apply(clean_text)
    print("Text cleaning completed")

    # Remove exact duplicates by ID
    before_dedup = len(df)
    df = df.drop_duplicates(subset=["id"])
    print(f"Removed {before_dedup - len(df)} duplicate posts")

    # Remove similar titles
    before_fuzzy = len(df)
    df = remove_near_duplicates(df)
    print(f"Removed {before_fuzzy - len(df)} similar posts")

    # Filter short posts
    before_filter = len(df)
    df = df[df["title"].str.len() > 10]
    print(f"Removed {before_filter - len(df)} posts with short titles")

    # Save cleaned data
    try:
        batch_id = datetime.now().isoformat()
        saved_count = db_handler.save_dataframe(df, "cleaned_posts", batch_id)
        db_handler.close()
        print(f"Saved {saved_count} cleaned posts")
        
    except Exception as e:
        print(f"Failed to save cleaned data: {str(e)}")
        raise
    
    return df

if __name__ == "__main__":
    df = clean_dataset()
    print(f"Cleaning completed: {len(df)} posts remaining")