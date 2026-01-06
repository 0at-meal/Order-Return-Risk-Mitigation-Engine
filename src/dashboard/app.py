import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go

DB_PATH = 'rto_engine.db'

def get_connection():
    return sqlite3.connect(DB_PATH)

st.set_page_config(page_title="RTO Prevention Engine", layout="wide")

st.title("RTO Prevention Engine - Command Center")

st.sidebar.header("Configuration")
date_range = st.sidebar.date_input("Date Range", [])
prob_threshold = st.sidebar.slider("Blocking Threshold (Probability)", 0.0, 1.0, 0.5, 0.05)

conn = get_connection()

st.header("Executive Summary")

query = f"""
SELECT * FROM model_predictions 
"""
df = pd.read_sql(query, conn)
df['order_date'] = pd.to_datetime(df['order_date'])

df['is_blocked'] = df['pred_prob'] > prob_threshold
df['correct_block'] = (df['is_blocked']) & (df['actual_rto'] == 1)
df['false_block'] = (df['is_blocked']) & (df['actual_rto'] == 0) # Missed Revenue Risk

total_orders = len(df)
total_rto_actual = df['actual_rto'].sum()
rto_rate_actual = total_rto_actual / total_orders
blocked_count = df['is_blocked'].sum()
saved_rto_count = df['correct_block'].sum()
false_block_count = df['false_block'].sum()

shipping_saved = saved_rto_count * 100 
revenue_risked = df[df['false_block']]['order_value'].sum()

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("Orders Processed", f"{total_orders:,}")
kpi2.metric("Actual RTO Rate", f"{rto_rate_actual:.1%}")
kpi3.metric("Blocked Orders", f"{blocked_count:,}", f"{(blocked_count/total_orders):.1%} Rate")
kpi4.metric("Precision", f"{(saved_rto_count/blocked_count if blocked_count > 0 else 0):.1%}")

st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Financial Impact Analysis")
    st.write(f"**Shipping Cost Saved**: ₹{shipping_saved:,.0f}")
    st.write(f"**Potential Revenue Risk**: ₹{revenue_risked:,.0f}")
    
    fig_impact = go.Figure(go.Bar(
        x=['Shipping Saved', 'Revenue Risk'],
        y=[shipping_saved, revenue_risked],
        marker_color=['green', 'red']
    ))
    st.plotly_chart(fig_impact, use_container_width=True)

with col2:
    st.subheader("Threshold Sensitivity")

    fig_hist = px.histogram(df, x='pred_prob', color='actual_rto', nbins=50, 
                            title="Prediction Probability Distribution (0=Safe, 1=RTO)",
                            labels={'actual_rto': 'Is RTO'})
    fig_hist.add_vline(x=prob_threshold, line_dash="dash", line_color="black", annotation_text="Threshold")
    st.plotly_chart(fig_hist, use_container_width=True)


st.subheader("High Risk Orders (Blocked)")
st.dataframe(df[df['is_blocked']][['order_uuid', 'order_date', 'pred_prob', 'order_value', 'actual_rto']].sort_values('pred_prob', ascending=False).head(100))

conn.close()
