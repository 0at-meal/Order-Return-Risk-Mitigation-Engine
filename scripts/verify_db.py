import sqlite3
import pandas as pd

DB_PATH = 'rto_engine.db'

def verify():
    conn = sqlite3.connect(DB_PATH)
    tables = ['customers', 'orders', 'product_master', 'pincode_master', 'rto_reasons', 'delivery_providers']
    
    for t in tables:
        try:
            count = pd.read_sql(f"SELECT COUNT(*) as c FROM {t}", conn).iloc[0]['c']
            print(f"{t}: {count} rows")
            
            nulls = pd.read_sql(f"SELECT COUNT(*) as c FROM {t}", conn).iloc[0]['c']
            
        except Exception as e:
            print(f"{t}: Error - {e}")
    conn.close()

if __name__ == "__main__":
    verify()
