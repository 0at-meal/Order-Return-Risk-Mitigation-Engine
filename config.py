import os
from dataclasses import dataclass

@dataclass
class Config:
    DB_PATH: str = 'rto_engine.db'
    SCHEMA_PATH: str = 'src/database/schema.sql'
    RAW_DATA_PATH: str = 'data/raw'
    EXPORT_DIR: str = 'data/tableau'
    MODEL_DIR: str = 'models'
    MODEL_PATH: str = 'models/rto_pipeline_v1.pkl'
    PROB_THRESHOLD: float = 0.5

    @classmethod
    def setup(cls):
        os.makedirs(cls.RAW_DATA_PATH, exist_ok=True)
        os.makedirs(cls.EXPORT_DIR, exist_ok=True)
        os.makedirs(cls.MODEL_DIR, exist_ok=True)

config = Config()
config.setup()
