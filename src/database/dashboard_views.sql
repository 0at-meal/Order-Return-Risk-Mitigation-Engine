-- VIEWS for Dashboard

DROP VIEW IF EXISTS view_daily_metrics;
DROP VIEW IF EXISTS view_model_performance;

CREATE VIEW view_daily_metrics AS
SELECT 
    date(order_date) as order_date,
    COUNT(DISTINCT order_uuid) as total_orders,
    SUM(CASE WHEN is_rto = 1 THEN 1 ELSE 0 END) as total_rtos,
    AVG(CASE WHEN is_rto = 1 THEN 1.0 ELSE 0.0 END) as rto_rate,
    SUM(order_value) as total_gmv,
    SUM(CASE WHEN is_rto = 1 THEN order_value ELSE 0 END) as rto_value_loss,
    SUM(CASE WHEN is_rto = 1 THEN forward_shipping_cost + reverse_shipping_cost ELSE 0 END) as shipping_loss
FROM orders
GROUP BY date(order_date);

CREATE VIEW view_model_performance AS
SELECT 
    date(t.order_date) as date,
    COUNT(t.order_uuid) as total_orders,
    SUM(t.actual_rto) as actual_rtos,
    SUM(CASE WHEN t.pred_prob > 0.5 THEN 1 ELSE 0 END) as flagged_orders,
    SUM(CASE WHEN t.pred_prob > 0.5 AND t.actual_rto = 1 THEN 1 ELSE 0 END) as true_positives,
    SUM(CASE WHEN t.pred_prob > 0.5 AND t.actual_rto = 0 THEN 1 ELSE 0 END) as false_positives
FROM model_predictions t
GROUP BY date(t.order_date);

DROP VIEW IF EXISTS view_rolling_model_performance;
CREATE VIEW view_rolling_model_performance AS
SELECT
    date(order_date)                                          AS day,
    COUNT(*)                                                  AS total,
    SUM(actual_rto)                                           AS actual_rtos,
    SUM(CASE WHEN pred_prob > 0.5 AND actual_rto = 1 THEN 1 ELSE 0 END) AS tp,
    SUM(CASE WHEN pred_prob > 0.5 AND actual_rto = 0 THEN 1 ELSE 0 END) AS fp,
    -- 7-day rolling precision using window function
    ROUND(
        AVG(
            CAST(CASE WHEN pred_prob > 0.5 AND actual_rto = 1 THEN 1 ELSE 0 END AS REAL) /
            NULLIF(CAST(CASE WHEN pred_prob > 0.5 THEN 1 ELSE 0 END AS REAL), 0)
        ) OVER (ORDER BY date(order_date) ROWS BETWEEN 6 PRECEDING AND CURRENT ROW),
    4) AS rolling_7d_precision
FROM model_predictions
GROUP BY date(order_date)
ORDER BY day;
