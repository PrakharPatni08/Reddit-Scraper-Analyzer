"""
Reddit Career Posts Analyzer
Streamlit web application for analyzing career-related Reddit discussions.
"""
import streamlit as st
import pandas as pd
import os
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
from scraper import fetch_posts
from cleaner import clean_dataset
from annotator_auto import annotate_data
from database import MongoDBHandler

def run_pipeline(subreddit="cscareerquestions", limit=60):
    """
    Execute complete data processing pipeline.
    
    Args:
        subreddit (str): Subreddit to analyze
        limit (int): Number of posts to process
        
    Returns:
        pandas.DataFrame: Processed data or None if failed
    """
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Step 1: Data collection
        status_text.text("Scraping Reddit posts...")
        progress_bar.progress(25)
        
        df_raw = fetch_posts(subreddit=subreddit, limit=limit)
        st.success(f"Scraped {len(df_raw)} posts from r/{subreddit}")
        
        # Step 2: Data cleaning
        status_text.text("Cleaning data...")
        progress_bar.progress(50)
        
        df_cleaned = clean_dataset()
        st.success(f"Cleaned data: {len(df_cleaned)} posts remaining")
        
        # Step 3: Data annotation
        status_text.text("Categorizing posts...")
        progress_bar.progress(75)
        
        df_annotated = annotate_data()
        st.success(f"Categorized {len(df_annotated)} posts")
        
        # Complete
        progress_bar.progress(100)
        status_text.text("Pipeline completed successfully!")
        
        return df_annotated
        
    except Exception as e:
        st.error(f"Pipeline failed: {str(e)}")
        return None

def display_analytics(df):
    """Show data analytics and visualizations"""
    if df is None or df.empty:
        st.warning("No data to display")
        return
    
    st.header("Data Analytics Dashboard")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Posts", len(df))
    with col2:
        st.metric("Avg Score", f"{df['score'].mean():.1f}")
    with col3:
        st.metric("Categories", df['category'].nunique())
    with col4:
        st.metric("Experience Levels", df['experience_level'].nunique())
    
    # Category breakdown
    st.subheader("Post Categories")
    category_counts = df['category'].value_counts()
    fig_cat = px.pie(
        values=category_counts.values, 
        names=category_counts.index,
        title="Distribution of Post Categories"
    )
    st.plotly_chart(fig_cat, use_container_width=True)
    
    # Experience level breakdown
    st.subheader("Experience Levels")
    exp_counts = df['experience_level'].value_counts()
    fig_exp = px.bar(
        x=exp_counts.index, 
        y=exp_counts.values,
        title="Posts by Experience Level",
        labels={'x': 'Experience Level', 'y': 'Number of Posts'}
    )
    st.plotly_chart(fig_exp, use_container_width=True)
    
    # Score analysis by category
    st.subheader("Post Performance by Category")
    fig_score = px.box(
        df, 
        x='category', 
        y='score',
        title="Post Scores by Category"
    )
    fig_score.update_layout(xaxis_tickangle=45)
    st.plotly_chart(fig_score, use_container_width=True)
    
    # Top performing posts
    st.subheader("Top Posts")
    top_posts = df.nlargest(10, 'score')[['title', 'category', 'experience_level', 'score']]
    st.dataframe(top_posts, use_container_width=True)

def display_data_preview(df):
    """Show filterable data preview"""
    if df is None or df.empty:
        return
    
    st.header("Data Explorer")
    
    # Filter controls
    col1, col2 = st.columns(2)
    with col1:
        categories = ['All'] + list(df['category'].unique())
        selected_category = st.selectbox("Filter by Category", categories)
    
    with col2:
        exp_levels = ['All'] + list(df['experience_level'].unique())
        selected_exp = st.selectbox("Filter by Experience", exp_levels)
    
    # Apply filters
    filtered_df = df.copy()
    if selected_category != 'All':
        filtered_df = filtered_df[filtered_df['category'] == selected_category]
    if selected_exp != 'All':
        filtered_df = filtered_df[filtered_df['experience_level'] == selected_exp]
    
    st.write(f"Showing {len(filtered_df)} posts")
    
    # Display filtered data
    display_columns = ['title', 'category', 'experience_level', 'score', 'created_utc']
    st.dataframe(filtered_df[display_columns], use_container_width=True)

def display_database_stats():
    """Show MongoDB collection status"""
    try:
        db_handler = MongoDBHandler()
        
        st.sidebar.subheader("Database Collections")
        
        collections = ["raw_posts", "cleaned_posts", "annotated_posts"]
        for collection in collections:
            stats = db_handler.get_collection_stats(collection)
            if stats['collection_exists']:
                st.sidebar.success(f"{collection}: {stats['total_documents']} docs")
            else:
                st.sidebar.info(f"{collection}: Empty")
        
        db_handler.close()
        
    except Exception as e:
        st.sidebar.error(f"Database unavailable: {str(e)}")

def main():
    st.set_page_config(
        page_title="Reddit Career Posts Analyzer",
        page_icon="�",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("Reddit Career Posts Analyzer")
    st.markdown("Automated analysis of career-related Reddit discussions")
    
    # Show database status
    display_database_stats()
    
    # Control panel
    st.sidebar.header("Pipeline Controls")
    
    subreddit = st.sidebar.text_input(
        "Subreddit", 
        value="cscareerquestions",
        help="Enter subreddit name without 'r/'"
    )
    
    limit = st.sidebar.slider(
        "Number of posts to scrape", 
        min_value=10, 
        max_value=200, 
        value=60,
        step=10
    )
    
    run_button = st.sidebar.button("Run Analysis Pipeline", type="primary")
    
    # Check for existing data
    try:
        db_handler = MongoDBHandler()
        annotated_stats = db_handler.get_collection_stats("annotated_posts")
        data_exists = annotated_stats['collection_exists']
        db_handler.close()
        
        if data_exists:
            st.sidebar.success("Previous analysis found")
            load_existing = st.sidebar.button("Load Previous Results")
        else:
            st.sidebar.info("No previous data found")
            load_existing = False
            
    except Exception as e:
        st.sidebar.error("Database connection failed")
        load_existing = False
        data_exists = False
    
    # Main execution
    df = None
    
    if run_button:
        with st.spinner("Running analysis pipeline..."):
            df = run_pipeline(subreddit, limit)
    
    elif load_existing and data_exists:
        try:
            db_handler = MongoDBHandler()
            df = db_handler.load_dataframe("annotated_posts")
            db_handler.close()
            st.success(f"Loaded {len(df)} posts from database")
        except Exception as e:
            st.error(f"Failed to load data: {str(e)}")
    
    # Display results
    if df is not None and not df.empty:
        tab1, tab2 = st.tabs(["Analytics", "Data Explorer"])
        
        with tab1:
            display_analytics(df)
        
        with tab2:
            display_data_preview(df)
    
    else:
        st.info("Click 'Run Analysis Pipeline' to start analyzing Reddit posts!")
        
        # Show pipeline overview
        st.markdown("""
        **Analysis Pipeline:**
        
        1. **Data Collection**: Scrapes posts from specified subreddit
        2. **Data Cleaning**: Removes duplicates and normalizes text  
        3. **Categorization**: Classifies posts by topic and experience level
        4. **Visualization**: Provides interactive analytics dashboard
        
        **Post Categories**: Resume advice, salary discussions, interview prep, career growth, job transitions
        
        **Experience Levels**: Intern, junior, mid-level, senior developers
        """)

if __name__ == "__main__":
    main()