import sqlite3
import traceback
from contextlib import contextmanager
from datetime import datetime
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from config import config

@contextmanager
def pipeline_stage(stage: str, snapshot: str = None):
    conn = sqlite3.connect(config.DB_PATH)
    
    # Ensure the table exists just in case (though it should be created by schema.sql)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS pipeline_runs (
            run_id          INTEGER PRIMARY KEY AUTOINCREMENT,
            stage           TEXT NOT NULL,
            status          TEXT NOT NULL CHECK(status IN ('running', 'success', 'failed')),
            started_at      TIMESTAMP NOT NULL DEFAULT (datetime('now')),
            finished_at     TIMESTAMP,
            rows_affected   INTEGER,
            error_msg       TEXT,
            data_snapshot   TEXT
        )
    """)
    
    conn.execute("""
        INSERT INTO pipeline_runs (stage, status, data_snapshot)
        VALUES (?, 'running', ?)
    """, (stage, snapshot))
    conn.commit()
    
    run_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
    
    try:
        yield conn
        conn.execute("""
            UPDATE pipeline_runs
            SET status = 'success', finished_at = datetime('now')
            WHERE run_id = ?
        """, (run_id,))
        conn.commit()
    except Exception as e:
        conn.execute("""
            UPDATE pipeline_runs
            SET status = 'failed', finished_at = datetime('now'), error_msg = ?
            WHERE run_id = ?
        """, (str(traceback.format_exc())[:2000], run_id))
        conn.commit()
        raise
    finally:
        conn.close()
