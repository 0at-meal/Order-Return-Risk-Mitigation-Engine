import sqlite3
import pandas as pd

DB_PATH = 'rto_engine.db'

def inspect_features():
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql("SELECT * FROM model_train_data LIMIT 5", conn)
        print("Model Data Preview:")
        print(df)
        
        print("\nCorrelation with Target:")

        full_df = pd.read_sql("SELECT is_rto, cust_rto_rate, pin_risk_score, order_value, account_age_days FROM model_train_data", conn)
        print(full_df.corr()['is_rto'])
        
    except Exception as e:
        print(f"Error: {e}")
    conn.close()

if __name__ == "__main__":
    inspect_features()
