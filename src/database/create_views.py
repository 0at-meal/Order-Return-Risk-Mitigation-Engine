import sqlite3

DB_PATH = 'rto_engine.db'
SQL_PATH = 'src/database/dashboard_views.sql'

def create_views():
    conn = sqlite3.connect(DB_PATH)
    with open(SQL_PATH, 'r') as f:
        sql = f.read()
    conn.executescript(sql)
    conn.close()
    print("Views created successfully.")

if __name__ == "__main__":
    create_views()
