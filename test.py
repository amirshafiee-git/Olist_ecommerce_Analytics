from ETL.Extract import extract_all

data = extract_all()

mqls = data["marketing_leads"]
deals = data["closed_deals"]
print("Has Company Values:")
print(deals["has_company"].value_counts(dropna=False))

print("\nHas GTIN Values:")
print(deals["has_gtin"].value_counts(dropna=False))

print("\nAverage Stock Values:")
print(deals["average_stock"].value_counts(dropna=False))

print("\nBusiness Type Values:")
print(deals["business_type"].value_counts(dropna=False))

print("\nDeclared Product Catalog Size:")
print(deals["declared_product_catalog_size"].describe())

print("\nMonthly Revenue:")
print(deals["declared_monthly_revenue"].describe())

merged = mqls.merge(
    deals,
    on="mql_id",
    how="left",
    validate="one_to_one",
    indicator=True
)

print("\nJoin Results:")
print(merged["_merge"].value_counts())
print("Final Rows:", len(merged))