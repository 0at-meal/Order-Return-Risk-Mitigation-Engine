import pandas as pd
import sqlite3
import pickle
import os
import numpy as np
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from config import config
from src.utils.logging import get_logger
from src.pipeline.stage import pipeline_stage

logger = get_logger(__name__)

def load_data(conn):
    df = pd.read_sql("SELECT * FROM model_train_data ORDER BY order_date", conn)
    return df

def batch_score(conn):
    if not os.path.exists(config.MODEL_PATH):
        logger.error(f"Model not found at {config.MODEL_PATH}. Train model first.")
        return

    logger.info("Loading data and model...")
    df = load_data(conn)
    
    with open(config.MODEL_PATH, 'rb') as f:
        pipeline = pickle.load(f)
        
    X = df.drop(columns=['order_uuid', 'is_rto', 'order_date', 'delivery_days'])
    
    cat_cols = X.select_dtypes(include=['object']).columns.tolist()
    X[cat_cols] = X[cat_cols].fillna('Missing')
    
    logger.info("Generating predictions...")
    probs = pipeline.predict_proba(X)[:, 1]
    
    results = pd.DataFrame({
        'order_uuid': df['order_uuid'],
        'order_date': df['order_date'],
        'actual_rto': df['is_rto'],
        'pred_prob': probs,
        'order_value': df['order_value'],
        'shipping_cost': 100 
    })
    
    logger.info("Saving predictions to 'model_predictions'...")
    results.to_sql('model_predictions', conn, if_exists='replace', index=False)
    
    conn.execute("CREATE INDEX IF NOT EXISTS idx_predictions_date ON model_predictions(order_date);")
    logger.info("Done.")

def main():
    with pipeline_stage('score') as conn:
        batch_score(conn)

if __name__ == "__main__":
    main()
