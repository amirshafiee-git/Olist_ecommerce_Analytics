
import os

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine

load_dotenv()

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
    echo=True
)

