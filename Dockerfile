FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Install git (required for get_git_sha in train_model.py)
RUN apt-get update && \
    apt-get install -y git && \
    rm -rf /var/lib/apt/lists/*

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the entire project
COPY . .

# Ensure necessary directories exist
RUN mkdir -p data/raw data/processed data/tableau models

# Default command to run the pipeline
CMD ["python", "scripts/run_pipeline.py"]
