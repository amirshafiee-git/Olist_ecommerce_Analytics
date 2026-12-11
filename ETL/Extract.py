
from pathlib import Path
import pandas as pd

RAW_DATA_PATH = Path(__file__).resolve().parent.parent / "data" 

FILES = {
    "customers": "olist_customers_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "closed_deals": "olist_closed_deals_dataset.csv",
    "marketing_leads": "olist_marketing_qualified_leads_dataset.csv",
    "category_translation": "product_category_name_translation.csv"
}

def extract_file(file_name):
    file_path = RAW_DATA_PATH / file_name
    return pd.read_csv(file_path)

def extract_all():
    data = {}
    for name, file_name in FILES.items():
        data[name] = extract_file(file_name)

    return data
