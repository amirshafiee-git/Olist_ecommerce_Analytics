# Brazilian E-Commerce Analytics

Final project of the Quera Data Analysis bootcamp (fall 2026).

An end-to-end analytics project built on the public Olist Brazilian e-commerce data: a **MySQL star-schema data warehouse** (SQLAlchemy), a **Python ETL pipeline** that loads it, **statistical analysis and hypothesis tests**, **machine learning models** (clustering, classification, delivery-time regression) and a **Power BI dashboard**.

## Architecture

```
Olist CSV files (data/)
        |
        v
  ETL (Extract -> Transform -> Load)
        |
        v
  MySQL data warehouse (brazilian_ecommerce_dw)
        |
        +--> Jupyter notebooks (analysis, hypothesis tests, ML)
        +--> Power BI dashboard
```

The warehouse is a star schema (see [ERD.md](ERD.md)):

| Type | Tables |
| --- | --- |
| Dimensions | `customers`, `products`, `sellers`, `geographies`, `leads` |
| Facts | `orders`, `order_items`, `payments`, `reviews`, `seller_acquisitions` |

## Repository structure

| Path | Description |
| --- | --- |
| `Config/Database.py` | Engine and connection settings, read from `.env` |
| `Models/` | SQLAlchemy models (`Base`, `Dimensions`, `Facts`) |
| `ETL/Extract.py` | Reads the raw Olist CSV files from `data/` |
| `ETL/Transform_dimensions.py` | Cleans and builds the dimension tables |
| `ETL/Transform_facts.py` | Cleans and builds the fact tables, resolves surrogate keys |
| `ETL/Column_policy.py` | Data-quality check that rejects low-value columns |
| `ETL/Load_dimensions.py` | Loads the dimension tables (upsert) |
| `ETL/Load_facts.py` | Loads the fact tables |
| `create_schema.py` | Creates the database and all tables |
| `Financial_Statistical_Analysis.ipynb` | Financial and statistical analysis |
| `Hypothesis_Tests.ipynb` | Hypothesis tests, effect sizes, regression diagnostics |
| `ml_models.ipynb` | Machine learning models |
| `analysis part 1 .ipynb` | Analysis, part 1 |
| `Dasboard.pbix`, `Theme.json` | Power BI dashboard and its theme |
| `ERD.md` | Entity-relationship diagram |
| `.env.example` | Template for environment variables |
| `requirements.txt` | Python dependencies |

## Prerequisites

- Python 3.10 or newer
- MySQL 8 (a running server and an account that can create databases)
- Power BI Desktop (only to open the dashboard, Windows)
- Git

## Installation

- Clone the repository.

  ```
  git clone https://github.com/amirshafiee-git/brazilian-ecommerce-analytics.git
  ```

  ```
  cd brazilian-ecommerce-analytics
  ```

- Create a virtual environment.

  ```
  python -m venv .venv
  ```

- Activate it.

  Windows (PowerShell):

  ```
  .venv\Scripts\Activate.ps1
  ```

  macOS / Linux:

  ```
  source .venv/bin/activate
  ```

- Install the requirements.

  ```
  pip install -r requirements.txt
  ```

## Get the data

The ETL reads 11 CSV files from a folder named `data` in the repository root. Download them from Kaggle and extract them there:

- [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- [Marketing Funnel by Olist](https://www.kaggle.com/datasets/olistbr/marketing-funnel-olist)

Expected files in `data/`:

```
olist_customers_dataset.csv
olist_geolocation_dataset.csv
olist_order_items_dataset.csv
olist_order_payments_dataset.csv
olist_order_reviews_dataset.csv
olist_orders_dataset.csv
olist_products_dataset.csv
olist_sellers_dataset.csv
olist_closed_deals_dataset.csv
olist_marketing_qualified_leads_dataset.csv
product_category_name_translation.csv
```

## Configure the database

- Copy the example environment file.

  Windows:

  ```
  copy .env.example .env
  ```

  macOS / Linux:

  ```
  cp .env.example .env
  ```

- Edit `.env` and set the following variables:

  ```
  DB_USER=your_mysql_user
  DB_PASSWORD=your_mysql_password
  DB_HOST=localhost
  DB_PORT=3306
  DB_NAME=brazilian_ecommerce_dw
  ```

  `DB_NAME` must be set explicitly. `DB_HOST` (default `localhost`) and `DB_PORT` (default `3306`) are optional.

- Never commit the `.env` file.

## Build the data warehouse

Run the following three steps **in this order**, from the repository root, with the virtual environment active. Each step depends on the previous one.

### Step 1: Create the schema

```
python create_schema.py
```

This creates the database `brazilian_ecommerce_dw` (`utf8mb4`) if it does not exist, creates all 10 tables, and prints the list of tables.

### Step 2: Load the dimensions

```
python -m ETL.Load_dimensions
```

Loads, in this order: `customers`, `products`, `leads`, `geographies`, `sellers`. The load is an upsert, so it can be re-run safely.

### Step 3: Load the facts

```
python -m ETL.Load_facts
```

Loads, in this order: `orders`, `order_items`, `payments`, `reviews`, `seller_acquisitions`. Facts look up the dimension keys loaded in step 2, so step 2 must finish first. The `reviews` table is cleared and fully reloaded on every run; the other facts are upserted.

> Use `python -m ETL.<module>` (not `python ETL/<file>.py`), so Python can resolve the `Config`, `Models` and `ETL` packages from the repository root.

### Verify the load

Run these queries in MySQL:

```sql
USE brazilian_ecommerce_dw;
```

```sql
SHOW TABLES;
```

```sql
SELECT
  (SELECT COUNT(*) FROM customers)           AS customers,
  (SELECT COUNT(*) FROM products)            AS products,
  (SELECT COUNT(*) FROM sellers)             AS sellers,
  (SELECT COUNT(*) FROM geographies)         AS geographies,
  (SELECT COUNT(*) FROM leads)               AS leads,
  (SELECT COUNT(*) FROM orders)              AS orders,
  (SELECT COUNT(*) FROM order_items)         AS order_items,
  (SELECT COUNT(*) FROM payments)            AS payments,
  (SELECT COUNT(*) FROM reviews)             AS reviews,
  (SELECT COUNT(*) FROM seller_acquisitions) AS seller_acquisitions;
```

## Run the notebooks

All notebooks read from the MySQL warehouse, so complete the three build steps first.

- Start Jupyter from the repository root (the notebooks import `Config.Database`).

  ```
  jupyter notebook
  ```

- Notebooks:

  | Notebook | Content |
  | --- | --- |
  | `analysis part 1 .ipynb` | Analysis, part 1 |
  | `Financial_Statistical_Analysis.ipynb` | Revenue, payments and statistical analysis |
  | `Hypothesis_Tests.ipynb` | Normality checks, Wilcoxon, Mann-Whitney U, chi-square with Cramer's V, multiple-testing correction, regression diagnostics (VIF) |
  | `ml_models.ipynb` | KMeans + PCA clustering, Logistic Regression, Ridge and Random Forest regression, TF-IDF text features |

## Machine learning

`ml_models.ipynb` follows a leakage-safe workflow:

- Split the data into train / validation / test sets.
- Fit scalers and encoders on the training set only (scikit-learn `Pipeline` and `ColumnTransformer`).
- Select models on the validation set.
- Report the final performance once on the test set.

Trained models are serialized with `pickle`. To load one:

```python
import pickle
from pathlib import Path

for path in Path("models").glob("*.pkl"):
    with open(path, "rb") as f:
        model = pickle.load(f)
    print(path.name, "->", type(model).__name__)
```

Only load pickle files that you created or trust.

## Dashboard

- Open `Dasboard.pbix` in Power BI Desktop.
- Apply the theme: **View -> Themes -> Browse for themes**, then choose `Theme.json`.
- If Power BI asks for a data source, point it to your MySQL server and the `brazilian_ecommerce_dw` database. Power BI needs the MySQL connector installed to connect to MySQL.

## Security notes

- Keep credentials in `.env` only; `.env` must be listed in `.gitignore`.
- Do not hard-code connection strings in notebooks. Reuse the shared engine instead:

  ```python
  from Config.Database import engine
  ```

- Do not commit `.venv/` or `__pycache__/`. Add them to `.gitignore`:

  ```
  .venv/
  __pycache__/
  *.pyc
  .env
  ```

## Troubleshooting

- **`ModuleNotFoundError: No module named 'Config'` (or `ETL`, `Models`)**: run the commands from the repository root and use `python -m ETL.Load_dimensions` / `python -m ETL.Load_facts`. In notebooks, start Jupyter from the repository root.
- **`ModuleNotFoundError: No module named 'Models'` on Linux/macOS**: the code imports `Models`, and these systems are case-sensitive. Make sure the folder is named exactly `Models` (not `models`).
- **`FileNotFoundError` for an Olist CSV**: the raw files must be in a folder named exactly `data` in the repository root (lowercase on Linux/macOS).
- **`Access denied for user`**: check `DB_USER` and `DB_PASSWORD` in `.env`.
- **`Can't connect to MySQL server`**: make sure MySQL is running and `DB_HOST` / `DB_PORT` are correct.
- **`RuntimeError: 'cryptography' package is required`**: run `pip install cryptography`.
- **Tables are created in no database or `No database selected`**: `DB_NAME` is missing in `.env`.
- **`ValueError: <table> has low-value columns`**: the data-quality check in `ETL/Column_policy.py` found a column that is mostly null, constant, dominant or mostly zero. Check that the raw CSV files are complete and unmodified.
- **A load fails because of missing dimension keys**: run step 2 (dimensions) completely before step 3 (facts).
- **Very long console output**: the engine is created with `echo=True`, which prints every SQL statement. Set `echo=False` in `Config/Database.py` to silence it.
