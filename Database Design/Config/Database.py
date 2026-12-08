
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine

ENV_PATH = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_PATH)

DATABASE_NAME = os.getenv("DB_NAME", "brazilian_ecommerce_dw")

database_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "3306")),
    query={"charset": "utf8mb4"},
    database=os.getenv("DB_NAME")
)

engine = create_engine(
    database_url,
    pool_pre_ping=True,
    echo=False
)

