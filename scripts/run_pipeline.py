import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.utils.logging import get_logger
from src.etl.load_data import main as run_etl
from src.features.build_features import main as run_features
from src.models.train_model import main as run_training
from src.models.batch_score import main as run_scoring
from src.dashboard.export_tableau import export_views

logger = get_logger(__name__)

def run_all():
    logger.info("=== Starting Pipeline Execution ===")
    
    try:
        logger.info("Step 1: ETL")
        run_etl()
        
        logger.info("Step 2: Feature Engineering")
        run_features()
        
        logger.info("Step 3: Model Training")
        run_training()
        
        logger.info("Step 4: Batch Scoring")
        run_scoring()
        
        logger.info("Step 5: Exporting views for Tableau")
        export_views()
        
        logger.info("=== Pipeline Execution Completed Successfully ===")
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_all()
