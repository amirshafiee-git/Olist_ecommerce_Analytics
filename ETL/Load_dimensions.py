
from Config.Database import engine
from ETL.Extract import extract_all
from ETL.Transform_dimensions import transform_dim_date
import pandas as pd

def load_dim_date():
    data = extract_all()
    dim_date = transform_dim_date(data)

    dim_date.to_sql(
        name="dim_date",
        con=engine,
        if_exists="append",
        index=False,
        chunksize=1000
    )

    print(f"Loaded {len(dim_date)} rows into dim_date")


if __name__ == "__main__":
    load_dim_date()
