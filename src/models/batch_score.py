import pandas as pd
import sqlite3
import pickle
import os
import numpy as np

DB_PATH = 'rto_engine.db'
MODEL_PATH = 'models/hist_gbm.pkl'

def load_data():
    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql("SELECT * FROM model_train_data ORDER BY order_date", conn)
    conn.close()
    return df

def batch_score():
    if not os.path.exists(MODEL_PATH):
        print("Model not found. Train model first.")
        return

    print("Loading data and model...")
    df = load_data()
    
    with open(MODEL_PATH, 'rb') as f:
        clf = pickle.load(f)
        
    X = df.drop(columns=['order_uuid', 'is_rto', 'order_date', 'delivery_days'])
       
    from sklearn.preprocessing import OrdinalEncoder
    cat_cols = X.select_dtypes(include=['object']).columns.tolist()
    X[cat_cols] = X[cat_cols].fillna('Missing')

    split_idx = int(len(df) * 0.8)
    X_train_part = X.iloc[:split_idx].copy()
    
    encoder = OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=np.nan)
    encoder.fit(X_train_part[cat_cols])
    
    X[cat_cols] = encoder.transform(X[cat_cols])
    
    print("Generating predictions...")
    probs = clf.predict_proba(X)[:, 1]
    
    results = pd.DataFrame({
        'order_uuid': df['order_uuid'],
        'order_date': df['order_date'],
        'actual_rto': df['is_rto'],
        'pred_prob': probs,
        'order_value': df['order_value'],
        'shipping_cost': 100 
    })
    
    print("Saving predictions to 'model_predictions'...")
    conn = sqlite3.connect(DB_PATH)
    results.to_sql('model_predictions', conn, if_exists='replace', index=False)
    conn.close()
    print("Done.")

if __name__ == "__main__":
    batch_score()
