import pandas as pd
import sqlite3
import numpy as np
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from config import config
from src.utils.logging import get_logger
from src.pipeline.stage import pipeline_stage

logger = get_logger(__name__)

def load_raw_data(conn):
    logger.info("Loading raw data from database...")
    query = """
    SELECT 
        o.*,
        c.registration_date,
        c.customer_segment,
        p.tier,
        p.region,
        p.is_urban,
        prod.product_subcategory,
        d.provider_name
    FROM orders o
    LEFT JOIN customers c ON o.customer_id = c.customer_id
    LEFT JOIN pincode_master p ON o.pincode = p.pincode
    LEFT JOIN product_master prod ON o.product_id = prod.product_id
    LEFT JOIN delivery_providers d ON o.provider_id = d.provider_id
    ORDER BY o.order_date
    """
    return pd.read_sql(query, conn)

def calculate_customer_history(df):
    logger.info("Calculating customer history...")
    df = df.sort_values('order_date')
    
    df['cust_past_orders'] = df.groupby('customer_id')['order_id'].transform(
        lambda x: x.expanding().count().shift(1)
    ).fillna(0)
    
    df['cust_past_rtos'] = df.groupby('customer_id')['is_rto'].transform(
        lambda x: x.expanding().sum().shift(1)
    ).fillna(0)

    df['cust_rto_rate'] = (df['cust_past_rtos'] / df['cust_past_orders']).fillna(0)
    return df

def calculate_pincode_risk(df):
    logger.info("Calculating pincode risk (smoothed)...")
    df['pin_past_orders'] = df.groupby('pincode')['order_id'].transform(
        lambda x: x.expanding().count().shift(1)
    ).fillna(0)
    
    df['pin_past_rtos'] = df.groupby('pincode')['is_rto'].transform(
        lambda x: x.expanding().sum().shift(1)
    ).fillna(0)

    global_rto_rate = df['is_rto'].mean()
    C = 10
    
    df['pin_risk_score'] = (df['pin_past_rtos'] + (C * global_rto_rate)) / (df['pin_past_orders'] + C)
    return df

def engineer_features(df):
    logger.info("Engineering derived features...")
    df['order_date'] = pd.to_datetime(df['order_date'])
    df['registration_date'] = pd.to_datetime(df['registration_date'])
    df['account_age_days'] = (df['order_date'] - df['registration_date']).dt.days
    
    df['order_hour'] = df['order_date'].dt.hour
    df['order_dow'] = df['order_date'].dt.dayofweek
    df['is_weekend'] = df['order_dow'].isin([5, 6]).astype(int)

    df['high_val_cod'] = ((df['order_value'] > 2000) & (df['payment_mode'] == 'COD')).astype(int)

    df['tier'] = df['tier'].fillna('Unknown')
    df['region'] = df['region'].fillna('Unknown')
    return df

def validate_features(df):
    assert df['is_rto'].isnull().sum() == 0, "Target has nulls - stop"
    assert df['cust_rto_rate'].between(0, 1).all(), "RTO rate out of range"
    assert df['pin_risk_score'].between(0, 1).all(), "Pin risk out of range"
    assert len(df) > 1000, f"Too few rows: {len(df)}"
    logger.info("Feature validation passed", extra={"rows": len(df)})

def save_features(conn, df):
    logger.info("Saving features to 'model_train_data'...")
    model_df = df[[
        'order_uuid', 'is_rto', 'order_date',
        'cust_past_orders', 'cust_past_rtos', 'cust_rto_rate', 'account_age_days',
        'pin_risk_score', 'tier', 'region', 'is_urban',
        'order_value', 'payment_mode', 'provider_name', 'delivery_days',
        'order_hour', 'is_weekend', 'high_val_cod', 'product_category'
    ]].copy()
    
    # Idempotent write
    model_df.to_sql('model_train_data', conn, if_exists='replace', index=False)
    logger.info("Features saved successfully.")

def main():
    with pipeline_stage('features') as conn:
        df = load_raw_data(conn)
        df = calculate_customer_history(df)
        df = calculate_pincode_risk(df)
        df = engineer_features(df)
        validate_features(df)
        save_features(conn, df)

if __name__ == "__main__":
    main()
