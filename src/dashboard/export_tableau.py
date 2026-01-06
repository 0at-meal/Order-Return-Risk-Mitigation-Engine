import pandas as pd
import sqlite3
import os

DB_PATH = 'rto_engine.db'
EXPORT_DIR = 'data/tableau'

def export_views():
    if not os.path.exists(EXPORT_DIR):
        os.makedirs(EXPORT_DIR)
        
    conn = sqlite3.connect(DB_PATH)
    
    views = {
        'daily_metrics': 'SELECT * FROM view_daily_metrics',
        'model_performance': 'SELECT * FROM view_model_performance',
        'high_risk_orders': """
            SELECT 
                p.order_uuid, p.order_date, p.pred_prob, p.actual_rto, 
                o.order_value, o.payment_mode, o.pincode, d.provider_name
            FROM model_predictions p
            JOIN orders o ON p.order_uuid = o.order_uuid
            LEFT JOIN delivery_providers d ON o.provider_id = d.provider_id
            WHERE p.pred_prob > 0.5
        """
    }
    
    print(f"Exporting to {EXPORT_DIR}...")
    
    for name, query in views.items():
        try:
            print(f"Exporting {name}...")
            df = pd.read_sql(query, conn)
            file_path = os.path.join(EXPORT_DIR, f"{name}.csv")
            df.to_csv(file_path, index=False)
            print(f"Saved {len(df)} rows to {file_path}")
        except Exception as e:
            print(f"Error exporting {name}: {e}")
            
    conn.close()
    print("Export complete.")

if __name__ == "__main__":
    export_views()
