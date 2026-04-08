import pandas as pd
import numpy as np

def load_data(file_path):
    """Loads CSV data into a Pandas DataFrame."""
    try:
        df = pd.read_csv(file_path)
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return None

def preprocess_data(df):
    """
    Cleans and preprocesses data for ML.
    We separate features (X) and labels (y if available).
    """
    if df is None or df.empty:
        return None, None
    
    # Store customer ID and name for reference, but drop for ML
    meta_df = df[['customer_id', 'name']].copy()
    
    features = [
        'login_days_last_30', 
        'avg_session_duration_mins', 
        'support_tickets_opened', 
        'feature_adoption_score', 
        'days_since_last_login'
    ]
    
    X = df[features].copy()
    
    # Normalize features slightly or just fill NA
    X.fillna(0, inplace=True)
    
    y = df['churn_status'] if 'churn_status' in df.columns else None
    
    return X, y, meta_df

def process_pipeline(file_path):
    """Orchestrates the loading and preprocessing."""
    df = load_data(file_path)
    if df is not None:
        X, y, meta = preprocess_data(df)
        return X, y, meta, df
    return None, None, None, None
