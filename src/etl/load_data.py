import pandas as pd
import sqlite3
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from config import config
from src.utils.logging import get_logger
from src.pipeline.stage import pipeline_stage

logger = get_logger(__name__)

def init_db():
    logger.info("Initializing database...")
    conn = sqlite3.connect(config.DB_PATH)
    with open(config.SCHEMA_PATH, 'r') as f:
        schema = f.read()
    conn.executescript(schema)
    conn.close()
    logger.info("Database initialized.")

def load_csv_to_db(conn, csv_name, table_name, deduplicate_cols=None, rename_map=None):
    file_path = os.path.join(config.RAW_DATA_PATH, csv_name)
    if not os.path.exists(file_path):
        logger.warning(f"File {file_path} not found. Skipping.")
        return

    logger.info(f"Loading {csv_name} into {table_name}...")
    df = pd.read_csv(file_path)
    df.columns = df.columns.str.strip()
    
    if rename_map:
        df.rename(columns=rename_map, inplace=True)

    if deduplicate_cols:
        existing_cols = [c for c in deduplicate_cols if c in df.columns]
        if len(existing_cols) == len(deduplicate_cols):
            df.drop_duplicates(subset=deduplicate_cols, inplace=True)
        else:
            logger.warning(f"Could not deduplicate {csv_name}, missing columns")

    try:
        # Idempotent: delete existing rows
        conn.execute(f"DELETE FROM {table_name}")
        df.to_sql(table_name, conn, if_exists='append', index=False)
        logger.info(f"Loaded {len(df)} rows into {table_name}.")
    except Exception as e:
        logger.error(f"Error loading {table_name}: {e}")
        raise

def main():
    init_db()

    pincode_map = {
        'pin_code': 'pincode',
        'tier_classification': 'tier',
        'urban_rural_flag': 'is_urban',
        'latitude': 'lat',
        'longitude': 'lon',
        'is_serviceable': 'serviceable'
    }
    
    order_map = {
        'pin_code': 'pincode'
    }
    
    with pipeline_stage('ingest', snapshot='local_csv') as conn:
        load_csv_to_db(conn, 'product_master.csv', 'product_master', deduplicate_cols=['product_id'])
        load_csv_to_db(conn, 'pincode_master.csv', 'pincode_master', deduplicate_cols=['pincode'], rename_map=pincode_map)
        load_csv_to_db(conn, 'rto_reasons.csv', 'rto_reasons', deduplicate_cols=['rto_reason_id'])
        load_csv_to_db(conn, 'delivery_providers.csv', 'delivery_providers', deduplicate_cols=['provider_id'])
        load_csv_to_db(conn, 'customers.csv', 'customers', deduplicate_cols=['customer_id'])
        load_csv_to_db(conn, 'orders.csv', 'orders', deduplicate_cols=['order_id'], rename_map=order_map)

if __name__ == "__main__":
    main()
