import os
from pymongo import MongoClient
import pandas as pd
from dotenv import load_dotenv
from datetime import datetime
import json

load_dotenv()

class MongoDBHandler:
    """Handles MongoDB operations for Reddit post data"""
    
    def __init__(self):
        self.connection_string = os.getenv("MONGODB_CONNECTION_STRING", "mongodb://localhost:27017/")
        self.database_name = os.getenv("MONGODB_DATABASE", "reddit_analyzer")
        self.client = None
        self.db = None
        self.connect()
    
    def connect(self):
        """Establish connection to MongoDB database"""
        try:
            self.client = MongoClient(self.connection_string)
            self.db = self.client[self.database_name]
            # Verify connection works
            self.client.admin.command('ping')
            print(f"Connected to MongoDB database: {self.database_name}")
        except Exception as e:
            print(f"MongoDB connection failed: {str(e)}")
            raise
    
    def save_dataframe(self, df, collection_name, batch_id=None):
        """Save DataFrame to MongoDB collection as JSON documents"""
        if df.empty:
            print(f"Warning: No data to save to {collection_name}")
            return 0
        
        collection = self.db[collection_name]
        records = df.to_dict('records')
        
        # Add batch tracking metadata
        current_time = datetime.now().isoformat()
        for record in records:
            record['_batch_id'] = batch_id or current_time
            record['_inserted_at'] = current_time
            
            # Handle NaN values for JSON compatibility
            for key, value in record.items():
                if pd.isna(value):
                    record[key] = None
        
        try:
            result = collection.insert_many(records)
            print(f"Saved {len(result.inserted_ids)} documents to {collection_name}")
            return len(result.inserted_ids)
        except Exception as e:
            print(f"Failed to save to {collection_name}: {str(e)}")
            raise
    
    def load_dataframe(self, collection_name, batch_id=None, limit=None):
        """Load data from MongoDB collection into DataFrame"""
        collection = self.db[collection_name]
        
        query = {}
        if batch_id:
            query['_batch_id'] = batch_id
        
        cursor = collection.find(query)
        if limit:
            cursor = cursor.limit(limit)
        
        records = list(cursor)
        if not records:
            print(f"No data found in {collection_name}")
            return pd.DataFrame()
        
        # Remove MongoDB internal fields
        for record in records:
            record.pop('_id', None)
            record.pop('_batch_id', None)
            record.pop('_inserted_at', None)
        
        df = pd.DataFrame(records)
        print(f"Loaded {len(df)} records from {collection_name}")
        return df
    
    def get_collection_stats(self, collection_name):
        """Get statistics about a collection"""
        collection = self.db[collection_name]
        count = collection.count_documents({})
        
        latest = collection.find_one(sort=[('_inserted_at', -1)])
        latest_batch = latest.get('_batch_id') if latest else None
        
        return {
            'total_documents': count,
            'latest_batch_id': latest_batch,
            'collection_exists': count > 0
        }
    
    def clear_collection(self, collection_name):
        """Clear all documents from a collection"""
        collection = self.db[collection_name]
        result = collection.delete_many({})
        print(f"Cleared {result.deleted_count} documents from {collection_name}")
        return result.deleted_count
    
    def close(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
            print("MongoDB connection closed")