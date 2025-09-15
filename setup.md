# 🕷️ Reddit Career Posts Analyzer

A comprehensive data pipeline that scrapes, cleans, and analyzes career-related Reddit posts using MongoDB and Streamlit. The system automatically categorizes posts and detects experience levels to provide insights into career discussions.

## 🚀 Features

- **Automated Reddit Scraping**: Fetches posts from career-focused subreddits
- **Data Cleaning Pipeline**: Removes duplicates and normalizes text
- **Intelligent Categorization**: Auto-categorizes posts into career topics
- **Experience Level Detection**: Identifies user experience levels from content
- **Interactive Dashboard**: Real-time analytics with Plotly visualizations
- **MongoDB Storage**: Pure NoSQL pipeline with JSON document storage
- **Streamlit Frontend**: User-friendly web interface

## 📊 Data Categories

### Post Categories:
- **Resume Advice**: CV, cover letter guidance
- **Salary & Compensation**: Pay discussions, offers, raises
- **Job Hopping**: Career transitions, job switching
- **Interview Prep**: Coding challenges, system design, interview tips
- **Career Growth**: Promotions, leadership, skill development
- **Other**: General career discussions

### Experience Levels:
- **Intern/Student**: College students, fresh graduates
- **Junior**: 0-2 years experience
- **Mid-level**: 3-5 years experience  
- **Senior**: 5+ years experience
- **Unspecified**: Cannot determine from context

## 🏗️ Architecture

```
Reddit API → raw_posts → cleaned_posts → annotated_posts → Dashboard
```

### MongoDB Collections:
1. **`raw_posts`**: Original scraped data from Reddit
2. **`cleaned_posts`**: Processed and deduplicated posts
3. **`annotated_posts`**: Categorized data with experience levels

## 📁 Project Structure

```
parikshaAI task/
├── data/                    # CSV backups (optional)
│   ├── raw_data.csv
│   ├── cleaned_data.csv
│   └── annotated_data.csv
│── database.py         # MongoDB handler
├── scraper.py              # Reddit data scraping
├── cleaner.py              # Data cleaning pipeline
├── annotator_auto.py       # Auto-categorization
├── app.py                  # Streamlit web interface
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables
├── __init__.py            # Package initialization
└── README.md              # This file
```

## 🛠️ Installation

### Prerequisites:
- Python 3.8+
- MongoDB Atlas account (free tier available)
- Reddit API credentials

### 1. Clone the repository:
```bash
git clone <repository-url>
cd "parikshaAI task"
```

### 2. Create virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
```

### 3. Install dependencies:
```bash
pip install -r requirements.txt
```

### 4. Set up Reddit API:
1. Go to https://www.reddit.com/prefs/apps
2. Create a new app:
   - **Type**: `script`
   - **Name**: `parikshak_scraper`
   - **Description**: `pariksha task`
   - **Redirect URI**: `http://localhost:8080`
3. Note your `client_id` and `secret`

### 5. Set up MongoDB Atlas:
1. Create account at https://cloud.mongodb.com/
2. Create a free cluster
3. Set up database user and network access
4. Get connection string

### 6. Configure environment variables:
Create `.env` file:
```env
# Reddit API Configuration
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_SECRET=your_reddit_secret
REDDIT_USERNAME=your_reddit_username
REDDIT_PASSWORD=your_reddit_password
REDDIT_USER_AGENT=parikshak_scraper

# MongoDB Configuration
MONGODB_CONNECTION_STRING=mongodb+srv://username:password@cluster.mongodb.net/?retryWrites=true&w=majority
MONGODB_DATABASE=reddit-analyzer
```

## 🚀 Usage

### Run the complete pipeline:
```bash
streamlit run app.py
```

### Or run individual components:
```bash
# Scrape data
python scraper.py

# Clean data
python cleaner.py

# Annotate data
python annotator_auto.py
```

### Web Interface:
1. Open browser to `http://localhost:8501`
2. Configure subreddit and post limit
3. Click "🚀 Run MongoDB Pipeline"
4. Explore analytics and data

## 📈 Dashboard Features

### Analytics Tab:
- **Basic Metrics**: Total posts, average scores, category distribution
- **Category Pie Chart**: Visual breakdown of post types
- **Experience Level Bar Chart**: Distribution by career level
- **Performance Box Plot**: Score analysis by category
- **Top Posts Table**: Highest-scoring discussions

### Data Explorer Tab:
- **Filter Options**: By category and experience level
- **Data Preview**: Tabular view of processed posts
- **Export Function**: Download filtered data as CSV

## ⚙️ Configuration

### Subreddit Options:
- `cscareerquestions` (default)
- `jobs`
- `careerguidance`
- `ITCareerQuestions`
- Any other career-related subreddit

### Pipeline Parameters:
- **Post Limit**: 10-200 posts per run
- **Deduplication Threshold**: 90% similarity (fuzzy matching)
- **Minimum Title Length**: 10 characters

## 🗄️ Database Schema

### Raw Posts Collection:
```json
{
  "_id": "ObjectId",
  "id": "reddit_post_id",
  "title": "Post title",
  "selftext": "Post content",
  "score": 42,
  "url": "https://reddit.com/...",
  "created_utc": 1234567890,
  "subreddit": "cscareerquestions",
  "_batch_id": "2025-09-15T01:25:08.946",
  "_inserted_at": "2025-09-15T01:25:08.946"
}
```

### Annotated Posts Collection:
```json
{
  // ... all fields from raw posts ...
  "category": "salary_compensation",
  "experience_level": "junior"
}
```

## 🔧 Development

### Adding New Categories:
Edit `annotator_auto.py`:
```python
def categorize_post(text: str) -> str:
    # Add new category logic
    if any(word in text for word in ["new_keywords"]):
        return "new_category"
```

### Custom Subreddit Analysis:
```python
# In scraper.py
df = fetch_posts(subreddit="your_subreddit", limit=100)
```

### Extending Data Pipeline:
1. Add new processing step in pipeline
2. Create new MongoDB collection
3. Update dashboard visualizations

## 📊 Sample Results

### Typical Category Distribution:
- **Interview Prep**: 35%
- **Salary & Compensation**: 25%
- **Career Growth**: 20%
- **Resume Advice**: 15%
- **Job Hopping**: 5%

### Experience Level Breakdown:
- **Junior**: 40%
- **Mid-level**: 30%
- **Senior**: 15%
- **Intern**: 10%
- **Unspecified**: 5%

## 🐛 Troubleshooting

### Common Issues:

**Reddit API Error:**
- Ensure Reddit app is type "script", not "web"
- Check username/password in `.env`
- Verify rate limits

**MongoDB Connection:**
- Confirm Atlas cluster is running
- Check network access settings
- Verify connection string format

**Empty Collections:**
- Run pipeline end-to-end
- Check MongoDB Compass connection
- Verify database name matches `.env`

**Streamlit Errors:**
- Update Plotly: `pip install plotly --upgrade`
- Check import statements
- Restart Streamlit server

## 📝 Dependencies

### Core Libraries:
- `pandas`: Data manipulation and analysis
- `praw`: Reddit API wrapper
- `pymongo`: MongoDB driver
- `streamlit`: Web application framework
- `plotly`: Interactive visualizations

### Processing Libraries:
- `beautifulsoup4`: HTML parsing
- `fuzzywuzzy`: Fuzzy string matching
- `regex`: Advanced text processing
- `tqdm`: Progress bars

### Full list in `requirements.txt`

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Reddit API for data access
- MongoDB Atlas for database hosting
- Streamlit community for web framework
- Career subreddit communities for valuable discussions

## 📧 Contact

**Author**: Alternative-Gap-6031  
**Project**: Reddit Career Posts Analyzer  
**Purpose**: Data analysis and career insights

---

**⭐ Star this repo if you found it helpful!**