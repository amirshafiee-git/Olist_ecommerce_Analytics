
from ETL.Extract import extract_all

data = extract_all()

products = data["products"]
categories = data["category_translation"]

print("Products")
print("Total Rows:", len(products))
print("Unique Product IDs:", products["product_id"].nunique())
print("Duplicate Product IDs:", products["product_id"].duplicated().sum())

print("\nNull Values:")
print(products.isnull().sum())

print("\nData Types:")
print(products.dtypes)

print("\nCategory Analysis")
print("Unique Product Categories:", products["product_category_name"].nunique())
print("Unique Translation Categories:", categories["product_category_name"].nunique())

print("\nDuplicate Translation Categories:")
print(categories["product_category_name"].duplicated().sum())

print("\nMissing English Translations:")
missing_categories = set(
    products["product_category_name"].dropna()
) - set(
    categories["product_category_name"].dropna()
)

print(len(missing_categories))
print(missing_categories)

print("\nNumeric Columns")
numeric_columns = [
    "product_name_lenght",
    "product_description_lenght",
    "product_photos_qty",
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm"
]

print(products[numeric_columns].describe())
