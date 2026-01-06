
import pandas as pd
import sqlite3
import numpy as np

DB_PATH = 'rto_engine.db'

def load_raw_data():
    conn = sqlite3.connect(DB_PATH)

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
    df = pd.read_sql(query, conn)
    conn.close()
    return df

def calculate_customer_history(df):
    print("Calculating customer history...")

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
    print("Calculating pincode risk (smoothed)...")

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
    print("Engineering derived features...")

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

def save_features(df):
    print("Saving features to 'model_train_data'...")
    conn = sqlite3.connect(DB_PATH)

    model_df = df[[
        'order_uuid', 'is_rto', 'order_date',

        'cust_past_orders', 'cust_past_rtos', 'cust_rto_rate', 'account_age_days',

        'pin_risk_score', 'tier', 'region', 'is_urban',

        'order_value', 'payment_mode', 'provider_name', 'delivery_days',
        'order_hour', 'is_weekend', 'high_val_cod', 'product_category'
    ]].copy()
    
    model_df.to_sql('model_train_data', conn, if_exists='replace', index=False)
    conn.close()
    print("Saved.")

def main():
    df = load_raw_data()
    df = calculate_customer_history(df)
    df = calculate_pincode_risk(df)
    df = engineer_features(df)
    save_features(df)

if __name__ == "__main__":
    main()
