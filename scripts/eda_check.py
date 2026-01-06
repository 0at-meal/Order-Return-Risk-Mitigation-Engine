import pandas as pd
import os
import glob

raw_path = 'data/raw'
files = glob.glob(os.path.join(raw_path, '*.csv'))

for f in files:
    print(f"--- {os.path.basename(f)} ---")
    try:
        df = pd.read_csv(f)
        print(f"Shape: {df.shape}")
        print("Columns:", df.columns.tolist())
        print("Head:")
        print(df.head(3))
        print("\n")
    except Exception as e:
        print(f"Error reading {f}: {e}")
