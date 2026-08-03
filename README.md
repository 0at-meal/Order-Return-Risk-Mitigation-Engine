# E-Commerce Return To Origin (RTO) Prevention Engine

An end-to-end Machine Learning & Data Engineering pipeline built with **Python, SQL, SQLite, Docker, and Scikit-Learn** to predict high-risk e-commerce orders and reduce Return-to-Origin (RTO) logistics expenses.

---

## Architecture & Engineering Highlights

* **Training-Serving Skew Prevention**: Bundled categorical encoders (`ColumnTransformer`) and `HistGradientBoostingClassifier` into unified `scikit-learn` Pipeline artifacts (`rto_pipeline_v1.pkl`), ensuring identical preprocessing during training and inference.
* **Idempotent Data Pipeline**: Engineered a custom `@pipeline_stage` context manager backed by a SQLite `pipeline_runs` table to log execution duration, status, and error stack traces for reproducible, retryable pipeline runs.
* **In-Database Model Registry**: Replaced unversioned text files with an in-database `model_runs` tracking table that logs model versions, Git SHAs, precision/recall/AUC metrics, and feature lists for every run.
* **Deep Relational SQL & Window Functions**: Implemented normalized star-schema tables with explicit Foreign Key constraints, multi-column indexes, and analytical SQL views using Window Functions (`OVER ... ROWS BETWEEN`) to track 7-day rolling precision metrics.
* **Production Observability & Containerization**: Built structured JSON logging across all pipeline modules and containerized the entire ecosystem with `Dockerfile` and `docker-compose.yml`.

---

## Solution Overview

### Core Strategy

The RTO Prevention Engine analyzes historical customer, geographic, product, and delivery partner patterns to:

1. **Score Orders at Ingestion**: Assign risk probabilities to incoming orders before dispatch.
2. **Prevent Reverse Logistics Losses**: Flag high-risk orders for pre-dispatch phone verification or alternative handling.
3. **Monitor Model Drift**: Track 7-day rolling precision and financial metrics via analytical SQL views and an executive Streamlit dashboard.

---

## Machine Learning & Pipeline Architecture

* **Algorithm**: `HistGradientBoostingClassifier` within `sklearn.pipeline.Pipeline`
* **Feature Engineering**:
  * Expanding-window customer RTO history & account age.
  * Laplace-smoothed pincode risk scores to prevent overfitting on low-traffic locations.
  * Order-time seasonality, high-value Cash on Delivery (COD) flags, and provider SLA metrics.
* **Pre-Training Quality Validation**: Feature matrix assertions (`validate_features`) check target non-nullity, rate boundaries, and data volume before training begins.

---

## Relational Database Schema & Tracking Tables

SQLite serves as the relational data store with normalized master and transactional tables:

- **`orders`**: Core order transactions, values, and RTO status.
- **`customers`**: Customer registration dates, segments, and order counts.
- **`product_master`**: Catalog attributes, categories, and weights.
- **`pincode_master`**: Geographic tiers, urban/rural flags, and serviceability.
- **`delivery_providers`**: Courier partner SLAs and performance data.
- **`model_runs`**: In-database experiment registry tracking model versions, Git SHAs, and metrics.
- **`pipeline_runs`**: Operational audit trail logging stage execution states (`running`, `success`, `failed`).
- **`model_predictions`**: Batch prediction probabilities and financial risk outputs.

---

## Project Structure

```
Return to Origin Prevention Engine/
├── Dockerfile                         # Container definition
├── docker-compose.yml                 # Multi-container orchestration (pipeline & dashboard)
├── config.py                          # Centralized configuration dataclass
├── requirements.txt                   # Pinned dependency specifications
├── README.md                          # Project documentation
├── data/
│   ├── raw/                           # Source CSV files
│   ├── processed/                     # Intermediate processed data
│   └── tableau/                       # Exported analytical CSV views
├── models/
│   └── rto_pipeline_v1.pkl            # Serialized sklearn pipeline artifact
├── src/
│   ├── config.py                      # Config references
│   ├── utils/
│   │   └── logging.py                 # Structured JSON logger
│   ├── pipeline/
│   │   └── stage.py                   # Idempotent stage context manager
│   ├── database/
│   │   ├── schema.sql                 # DDL with indexes, FKs, and tracking tables
│   │   ├── dashboard_views.sql        # Analytics views & SQL window functions
│   │   └── create_views.py
│   ├── etl/
│   │   └── load_data.py               # Idempotent ingestion pipeline
│   ├── features/
│   │   └── build_features.py          # Feature engineering & validation
│   ├── models/
│   │   ├── train_model.py             # Model training & experiment tracking
│   │   └── batch_score.py             # Inference & probability scoring
│   └── dashboard/
│       ├── app.py                     # Streamlit executive dashboard
│       └── export_tableau.py          # Data exporter
├── scripts/
│   ├── run_pipeline.py                # End-to-end master pipeline orchestrator
│   ├── verify_db.py                   # Database verification script
│   └── verify_features.py            # Feature verification script
└── notebooks/                         # Exploratory data analysis
```

---

## Quick Start & Running Instructions

### Option 1: Running via Docker (Recommended)

Run the end-to-end pipeline in a container:
```bash
docker compose up pipeline
```

Run the Streamlit Dashboard:
```bash
docker compose up dashboard
```
Open `http://localhost:8501` in your browser.

---

### Option 2: Running Locally

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Execute Full Pipeline**:
   Run ingestion, feature engineering, model training, scoring, and view exports in one command:
   ```bash
   python scripts/run_pipeline.py
   ```

3. **Launch Executive Dashboard**:
   ```bash
   streamlit run src/dashboard/app.py
   ```
