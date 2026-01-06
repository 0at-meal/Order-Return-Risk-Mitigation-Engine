import pandas as pd
import sqlite3
import numpy as np
import pickle
import os
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, precision_score, recall_score, roc_auc_score, confusion_matrix
from sklearn.preprocessing import OrdinalEncoder
from sklearn.ensemble import HistGradientBoostingClassifier

DB_PATH = 'rto_engine.db'
MODEL_DIR = 'models'
os.makedirs(MODEL_DIR, exist_ok=True)

def load_data():
    print("Loading data...")
    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql("SELECT * FROM model_train_data ORDER BY order_date LIMIT 25000", conn)
    conn.close()
    return df

def train_model():
    df = load_data()
    
    X = df.drop(columns=['order_uuid', 'is_rto', 'order_date', 'delivery_days']) 
    y = df['is_rto']

    cat_cols = X.select_dtypes(include=['object']).columns.tolist()
    print(f"Categorical Columns: {cat_cols}")

    X[cat_cols] = X[cat_cols].fillna('Missing')

    split_idx = int(len(df) * 0.8)
    X_train, X_test = X.iloc[:split_idx].copy(), X.iloc[split_idx:].copy()
    y_train, y_test = y.iloc[:split_idx], y.iloc[split_idx:]
    
    print(f"Train Shape: {X_train.shape}, Test Shape: {X_test.shape}")
    
    encoder = OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=np.nan)
    
    X_train[cat_cols] = encoder.fit_transform(X_train[cat_cols])
    X_test[cat_cols] = encoder.transform(X_test[cat_cols])

    is_categorical = [col in cat_cols for col in X_train.columns]
    
    clf = HistGradientBoostingClassifier(
        learning_rate=0.05,
        max_iter=200,
        max_depth=6,
        random_state=42,
        class_weight='balanced', 
        categorical_features=is_categorical,
        early_stopping=True
    )
    
    print("Training HistGradientBoosting...")
    clf.fit(X_train, y_train)
    
    print("Evaluating...")
    y_pred = clf.predict(X_test)
    y_prob = clf.predict_proba(X_test)[:, 1]
    
    # Metrics
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    auc = roc_auc_score(y_test, y_prob)
    
    print("\n--- Model Performance (Test Set) ---")
    print(f"Precision: {prec:.4f}")
    print(f"Recall:    {rec:.4f}")
    print(f"AUC:       {auc:.4f}")
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    report = classification_report(y_test, y_pred)
    print("\nClassification Report:")
    print(report)

    with open(os.path.join(MODEL_DIR, 'metrics.txt'), 'w') as f:
        f.write(f"Precision: {prec:.4f}\n")
        f.write(f"Recall: {rec:.4f}\n")
        f.write(f"AUC: {auc:.4f}\n")
        f.write("\n")
        f.write(report)
        
    with open(os.path.join(MODEL_DIR, 'hist_gbm.pkl'), 'wb') as f:
        pickle.dump(clf, f)
    
    print("Model saved.")

if __name__ == "__main__":
    train_model()
