# Automatic post categorization and annotation
"""
Automatically categorizes Reddit posts by topic and experience level.
Uses keyword-based rules for classification.
"""
import pandas as pd
import regex as re
from database import MongoDBHandler
from datetime import datetime

def categorize_post(text):
    """
    Classify posts into career-related categories.
    
    Args:
        text (str): Combined title and content text
        
    Returns:
        str: Category label
    """
    text = text.lower()

    # Resume and CV related posts
    if any(word in text for word in ["resume", "cv", "cover letter"]):
        return "resume_advice"
    
    # Salary and compensation discussions
    elif any(word in text for word in ["salary", "compensation", "stipend", "offer", "raise"]):
        return "salary_compensation"
    
    # Job switching and career transitions
    elif any(word in text for word in ["job hopping", "switching jobs", "quit", "leave company"]):
        return "job_hopping"
    
    # Interview preparation and coding challenges
    elif any(word in text for word in ["interview", "leetcode", "system design", "ds&a", "coding round"]):
        return "interview_prep"
    
    # Career advancement and growth
    elif any(word in text for word in ["promotion", "career growth", "level up", "cto", "manager"]):
        return "career_growth"
    
    else:
        return "other"

def detect_experience(text):
    """
    Determine experience level from post content.
    
    Args:
        text (str): Combined title and content text
        
    Returns:
        str: Experience level label
    """
    text = text.lower()

    # Students and interns
    if any(word in text for word in ["intern", "internship", "college", "fresh grad", "student"]):
        return "intern"
    
    # Junior developers
    elif any(word in text for word in ["junior", "entry level", "new grad", "0-2 years"]):
        return "junior"
    
    # Mid-level professionals
    elif any(word in text for word in ["mid-level", "mid level", "3-5 years", "developer ii"]):
        return "mid"
    
    # Senior professionals
    elif any(word in text for word in ["senior", "lead engineer", "staff engineer", "10+ years"]):
        return "senior"
    
    else:
        return "unspecified"

def annotate_data():
    """
    Add categories and experience levels to cleaned posts.
    
    Returns:
        pandas.DataFrame: Annotated post data
    """
    print("Starting annotation process...")
    
    try:
        db_handler = MongoDBHandler()
        df = db_handler.load_dataframe("cleaned_posts")
        
        if df.empty:
            print("No cleaned data found")
            db_handler.close()
            return pd.DataFrame()
            
        print(f"Loaded {len(df)} posts for annotation")
        
    except Exception as e:
        print(f"Failed to load data: {str(e)}")
        raise

    # Combine title and content for analysis
    combined_text = df["title"].fillna("") + " " + df["selftext"].fillna("")
    
    # Apply categorization
    print("Categorizing posts...")
    df["category"] = combined_text.apply(categorize_post)
    
    category_counts = df["category"].value_counts()
    print("Category distribution:")
    for category, count in category_counts.items():
        print(f"  {category}: {count}")

    # Apply experience level detection
    print("Detecting experience levels...")
    df["experience_level"] = combined_text.apply(detect_experience)
    
    exp_counts = df["experience_level"].value_counts()
    print("Experience level distribution:")
    for level, count in exp_counts.items():
        print(f"  {level}: {count}")

    # Save annotated data
    try:
        batch_id = datetime.now().isoformat()
        saved_count = db_handler.save_dataframe(df, "annotated_posts", batch_id)
        db_handler.close()
        print(f"Saved {saved_count} annotated posts")
        
    except Exception as e:
        print(f"Failed to save annotated data: {str(e)}")
        raise
    
    return df

if __name__ == "__main__":
    df = annotate_data()
    print(f"Annotation completed: {len(df)} posts processed")