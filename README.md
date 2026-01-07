# Order Return Risk Mitigation System

## Problem:

### The Challenge

Return to Origin (RTO) represents a significant operational and financial burden for e-commerce companies:

- **Logistics Costs**: Reverse shipping and handling incur substantial expenses
- **Customer Dissatisfaction**: Failed deliveries lead to poor customer experience
- **Operational Inefficiency**: Managing returns requires additional warehouse and customer service resources
- **Revenue Impact**: Direct loss of order value and increased refund processing overhead

### Current Impact

Without proactive intervention, a typical e-commerce operation experiences:
- High RTO rates across diverse delivery regions
- Inefficient resource allocation in managing returns
- Limited visibility into which orders are most at risk
- Reactive rather than preventive order management

---

## Solution:

### Core Strategy

The RTO Prevention Engine employs a **predictive machine learning model** to:

1. **Identify Risk Factors**: Analyze historical patterns across customer, product, location, and delivery dimensions
2. **Score Orders in Real-Time**: Assign risk probabilities to incoming orders before they are dispatched
3. **Enable Proactive Intervention**: Flag high-risk orders for alternative handling (verification, special packaging, selective fulfillment)
4. **Measure Impact**: Track saved costs and prevention success rates through an executive dashboard

### Key Capabilities

- **Customer Risk Profiling**: Evaluate customer history, segment, and past RTO patterns
- **Location Intelligence**: Identify high-risk pincodes, regions, and delivery tiers
- **Product Risk Assessment**: Factor product category, value, fragility, and weight into predictions
- **Provider Performance Analysis**: Consider delivery partner SLA and track record
- **Temporal Insights**: Capture seasonality and order timing effects

---

### Machine Learning Model

**Algorithm**: HistGradientBoosting Classifier
- Efficiently handles mixed categorical and numerical features
- Built-in support for categorical feature handling
- Early stopping to prevent overfitting
- Class weight balancing for imbalanced RTO distribution

**Key Features**:
- Customer historical metrics (past orders, RTO rate)
- Pincode-level risk scores (smoothed to handle low-traffic areas)
- Product category and product subcategory risk
- Delivery provider performance
- Order value and seasonality effects

**Performance Metrics**:
- Precision: Minimizes false positives (incorrectly flagged orders)
- Recall: Captures true RTO cases
- AUC: Measures overall discriminative ability across probability thresholds

### Data Pipeline

1. **Data Ingestion** (`src/etl/load_data.py`): Load raw CSV files into SQLite database
2. **Feature Engineering** (`src/features/build_features.py`): Transform raw data into ML-ready features
3. **Model Training** (`src/models/train_model.py`): Train and validate predictive model
4. **Batch Scoring** (`src/models/batch_score.py`): Generate risk probabilities for orders
5. **Dashboard Export** (`src/dashboard/export_tableau.py`): Prepare analytics data

---

## Data Sources

### Raw Data Files

| File | Purpose |
|------|---------|
| `customers.csv` | Customer profiles, segments, order history |
| `orders.csv` | Order details, delivery status, RTO flags |
| `product_master.csv` | Product attributes (category, value, weight, fragility) |
| `pincode_master.csv` | Geographic and serviceable location data |
| `delivery_providers.csv` | Courier partner SLA and performance data |
| `rto_reasons.csv` | RTO cause categories and classifications |

### Database Schema

SQLite database with normalized tables:
- **orders**: Core order transactions and RTO outcomes
- **customers**: Customer master data and segments
- **product_master**: Product catalog and attributes
- **pincode_master**: Geographic locations and serviceability
- **delivery_providers**: Courier partner information
- **rto_reasons**: Return reason taxonomy
- **model_train_data**: Feature-engineered training dataset
- **model_predictions**: Batch scoring results with probabilities

---

## Project Structure

```
Return to Origin Prevention Engine/
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── data/
│   ├── raw/                           # Source CSV files
│   ├── processed/                     # Intermediate processed data
│   └── tableau/                       # Dashboard data exports
├── src/
│   ├── etl/
│   │   └── load_data.py              # Data ingestion pipeline
│   ├── features/
│   │   └── build_features.py         # Feature engineering logic
│   ├── models/
│   │   ├── train_model.py            # Model training script
│   │   └── batch_score.py            # Batch prediction generation
│   ├── database/
│   │   ├── schema.sql                # Database schema definition
│   │   ├── create_views.sql          # Analytics views (dashboard)
│   │   └── dashboard_views.sql       # Tableau-compatible views
│   └── dashboard/
│       ├── app.py                    # Streamlit dashboard application
│       └── export_tableau.py         # Data export for Tableau
├── models/
│   ├── hist_gbm.pkl                  # Trained ML model (binary)
│   └── metrics.txt                   # Model performance metrics
├── notebooks/                        # Jupyter notebooks for EDA and analysis
├── scripts/
│   ├── eda_check.py                  # Exploratory Data Analysis
│   ├── verify_db.py                  # Database validation
│   └── verify_features.py            # Feature quality checks
└── docs/                             # Documentation (reserved)
```

---

---

## Key Metrics & KPIs

The dashboard tracks:

| Metric | Definition |
|--------|-----------|
| **Orders Processed** | Total number of orders scored by the model |
| **Actual RTO Rate** | Historical percentage of orders that resulted in RTO |
| **Blocked Orders** | Orders flagged as high-risk (above probability threshold) |
| **Prevention Rate** | Percentage of actual RTOs successfully identified (Recall) |
| **Precision** | Accuracy of blocked orders (% that were true RTOs) |
| **Shipping Cost Saved** | Estimated reverse logistics costs prevented |
| **Revenue at Risk** | Order value of false positives (missed revenue opportunity) |

---

## Configuration

### Model Threshold Tuning

Adjust the blocking probability threshold in the dashboard to balance:
- **Lower threshold** (e.g., 0.3): Higher sensitivity, more blocked orders, potential revenue loss
- **Higher threshold** (e.g., 0.7): Lower sensitivity, fewer blocks, higher RTO rate

### Feature Engineering Parameters

Modify smoothing constants in `build_features.py` to adjust:
- Customer risk weighting
- Pincode risk estimation (Laplace smoothing)
- Seasonal adjustment factors

---

## Model Performance

The HistGradientBoosting model is evaluated on a held-out test set using:

- **Precision**: Accuracy of positive predictions
- **Recall**: Coverage of actual RTO cases
- **ROC-AUC**: Overall discrimination performance
- **Confusion Matrix**: Breakdown of correct/incorrect predictions

Performance metrics are saved to `models/metrics.txt` after each training run.

## Future Enhancements

1. **Real-Time Scoring**: Deploy model as a REST API for order-at-intake scoring
2. **A/B Testing**: Measure business impact of intervention strategies
3. **Model Explainability**: Add SHAP values to explain individual predictions
4. **Multi-Model Ensemble**: Combine XGBoost with other algorithms for improved accuracy
5. **Automated Retraining**: Implement pipeline for periodic model updates
6. **Customizable Interventions**: Define automated actions (hold, re-route, waive shipping) based on risk scores
7. **Regional Calibration**: Develop region-specific models for localized patterns
8. **Provider Integration**: Connect to courier APIs for real-time order tracking


