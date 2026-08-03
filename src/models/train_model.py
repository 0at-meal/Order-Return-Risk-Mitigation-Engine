import pandas as pd
import sqlite3
import numpy as np
import pickle
import os
import sys
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, precision_score, recall_score, roc_auc_score, confusion_matrix
from sklearn.preprocessing import OrdinalEncoder
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import json
import subprocess

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from config import config
from src.utils.logging import get_logger
from src.pipeline.stage import pipeline_stage

logger = get_logger(__name__)

def get_git_sha():
    try:
        return subprocess.check_output(['git', 'rev-parse', '--short', 'HEAD']).decode().strip()
    except Exception:
        return None

def log_run(conn, version, train_rows, test_rows, features, prec, rec, auc, artifact_path):
    conn.execute("""
        INSERT INTO model_runs (model_version, git_sha, train_rows, test_rows, features,
                                precision, recall, auc, threshold, artifact_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (version, get_git_sha(), train_rows, test_rows,
          json.dumps(features), prec, rec, auc, 0.5, artifact_path))
    conn.commit()

def load_data(conn):
    logger.info("Loading data...")
    df = pd.read_sql("SELECT * FROM model_train_data ORDER BY order_date LIMIT 25000", conn)
    return df

def train_model(conn):
    df = load_data(conn)
    
    X = df.drop(columns=['order_uuid', 'is_rto', 'order_date', 'delivery_days']) 
    y = df['is_rto']

    cat_cols = X.select_dtypes(include=['object']).columns.tolist()
    num_cols = X.select_dtypes(exclude=['object']).columns.tolist()
    logger.info(f"Categorical Columns: {cat_cols}")

    X[cat_cols] = X[cat_cols].fillna('Missing')

    split_idx = int(len(df) * 0.8)
    X_train, X_test = X.iloc[:split_idx].copy(), X.iloc[split_idx:].copy()
    y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]
    
    logger.info(f"Train Shape: {X_train.shape}, Test Shape: {X_test.shape}")
    
    preprocessor = ColumnTransformer(
        transformers=[
            ('cat', OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=np.nan), cat_cols)
        ],
        remainder='passthrough'
    )
    
    is_categorical = [True] * len(cat_cols) + [False] * len(num_cols)
    
    pipeline = Pipeline([
        ('preprocessor', preprocessor),
        ('clf', HistGradientBoostingClassifier(
            learning_rate=0.05,
            max_iter=200,
            max_depth=6,
            random_state=42,
            class_weight='balanced', 
            categorical_features=is_categorical,
            early_stopping=True
        ))
    ])
    
    logger.info("Training HistGradientBoosting Pipeline...")
    pipeline.fit(X_train, y_train)
    
    logger.info("Evaluating...")
    y_pred = pipeline.predict(X_test)
    y_prob = pipeline.predict_proba(X_test)[:, 1]
    
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_prob)
    
    logger.info("--- Model Performance (Test Set) ---")
    logger.info(f"Precision: {prec:.4f}, Recall: {rec:.4f}, AUC: {auc:.4f}")
    logger.info(f"Confusion Matrix: \n{confusion_matrix(y_test, y_pred)}")
    
    report = classification_report(y_test, y_pred)
    logger.info(f"\nClassification Report:\n{report}")

    features = list(X.columns)
    log_run(conn, "v1", len(X_train), len(X_test), features, prec, rec, auc, config.MODEL_PATH)
    logger.info("Logged run to model_runs table.")
        
    with open(config.MODEL_PATH, 'wb') as f:
        pickle.dump(pipeline, f)
    
    logger.info("Model pipeline saved.")

def main():
    with pipeline_stage('train') as conn:
        train_model(conn)

if __name__ == "__main__":
    main()
