from pathlib import Path
import pandas as pd

data_path = Path("Data/Raw")

for file in data_path.glob("*.csv"):
    df = pd.read_csv(file)

    print(f"\n{'=' * 60}")
    print(f"File: {file.name}")
    print(f"Rows: {df.shape[0]:,}")
    print(f"Columns: {df.shape[1]}")
    print(df.columns.tolist())