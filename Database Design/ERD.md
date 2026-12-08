# ERD دیتابیس تحلیلی Olist

دیتابیس: `brazilian_ecommerce_dw` — ۱۰ جدول، مدل ستاره‌ای با کلیدهای Surrogate، روابط Foreign Key واقعی و تاریخ‌های `DATETIME`.

راهنمای نوع‌ها در نمودار (برای سازگاری با Mermaid):
`CHAR32` = `CHAR(32)`، `CHAR5` = `CHAR(5)`، `CHAR2` = `CHAR(2)`، `VARCHAR100` = `VARCHAR(100)`، `VARCHAR50` = `VARCHAR(50)`، `VARCHAR30` = `VARCHAR(30)`، `DECIMAL10_2` = `DECIMAL(10,2)`، `TINYINT1` = `TINYINT(1)`.

```mermaid
erDiagram
    customers {
        BIGINT customer_key PK "NOT NULL AUTO_INCREMENT"
        CHAR32 customer_unique_id UK "NOT NULL"
        CHAR5 customer_zip_code_prefix "NULL"
        VARCHAR100 customer_city "NULL"
        CHAR2 customer_state "NULL"
    }

    products {
        BIGINT product_key PK "NOT NULL AUTO_INCREMENT"
        CHAR32 product_id UK "NOT NULL"
        VARCHAR100 product_category_name "NULL"
        VARCHAR100 product_category_name_english "NULL"
        INT product_name_length "NULL"
        INT product_description_length "NULL"
        INT product_photos_qty "NULL"
        INT product_weight_g "NULL"
        INT product_length_cm "NULL"
        INT product_height_cm "NULL"
        INT product_width_cm "NULL"
    }

    geographies {
        BIGINT geography_key PK "NOT NULL AUTO_INCREMENT"
        CHAR5 zip_code_prefix "NOT NULL"
        VARCHAR100 city "NULL"
        CHAR2 state "NULL"
        FLOAT latitude "NULL"
        FLOAT longitude "NULL"
    }

    sellers {
        BIGINT seller_key PK "NOT NULL AUTO_INCREMENT"
        CHAR32 seller_id UK "NOT NULL"
        BIGINT geography_key FK "NULL"
    }

    leads {
        BIGINT lead_key PK "NOT NULL AUTO_INCREMENT"
        CHAR32 mql_id UK "NOT NULL"
        CHAR32 landing_page_id "NULL"
        VARCHAR100 origin "NULL"
        VARCHAR100 business_segment "NULL"
    }

    orders {
        BIGINT order_key PK "NOT NULL AUTO_INCREMENT"
        CHAR32 order_id UK "NOT NULL"
        CHAR32 customer_id "NOT NULL"
        BIGINT customer_key FK "NOT NULL"
        BIGINT customer_geography_key FK "NULL"
        DATETIME purchase_date "NOT NULL"
        DATETIME approved_date "NULL"
        DATETIME carrier_date "NULL"
        DATETIME delivered_date "NULL"
        DATETIME estimated_delivery_date "NULL"
        VARCHAR30 order_status "NOT NULL"
    }

    order_items {
        BIGINT order_item_key PK "NOT NULL AUTO_INCREMENT"
        CHAR32 order_id FK "NOT NULL"
        SMALLINT order_item_id "NOT NULL"
        BIGINT product_key FK "NOT NULL"
        BIGINT seller_key FK "NOT NULL"
        DATETIME shipping_limit_date "NULL"
        DECIMAL10_2 price "NOT NULL"
        DECIMAL10_2 freight_value "NOT NULL"
    }

    payments {
        BIGINT payment_key PK "NOT NULL AUTO_INCREMENT"
        CHAR32 order_id FK "NOT NULL"
        SMALLINT payment_sequential "NOT NULL"
        BIGINT customer_key FK "NOT NULL"
        VARCHAR50 payment_type "NOT NULL"
        SMALLINT payment_installments "NOT NULL"
        DECIMAL10_2 payment_value "NOT NULL"
    }

    reviews {
        BIGINT review_key PK "NOT NULL AUTO_INCREMENT"
        CHAR32 review_id "NOT NULL"
        CHAR32 order_id FK "NOT NULL"
        BIGINT customer_key FK "NOT NULL"
        DATETIME review_date "NOT NULL"
        DATETIME answer_date "NULL"
        SMALLINT review_score "NOT NULL"
        TEXT review_comment_title "NULL"
        TEXT review_comment_message "NULL"
    }

    seller_acquisitions {
        BIGINT acquisition_key PK "NOT NULL AUTO_INCREMENT"
        BIGINT lead_key FK "NOT NULL"
        BIGINT seller_key FK "NULL"
        DATETIME first_contact_date "NOT NULL"
        DATETIME won_date "NULL"
        TINYINT1 is_converted "NOT NULL"
        CHAR32 sdr_id "NULL"
        CHAR32 sr_id "NULL"
    }

    customers ||--o{ orders : "customer_key"
    geographies ||--o{ orders : "customer_geography_key"
    geographies ||--o{ sellers : "geography_key"
    orders ||--o{ order_items : "order_id"
    orders ||--o{ payments : "order_id"
    orders ||--o{ reviews : "order_id"
    customers ||--o{ payments : "customer_key"
    customers ||--o{ reviews : "customer_key"
    products ||--o{ order_items : "product_key"
    sellers ||--o{ order_items : "seller_key"
    leads ||--o{ seller_acquisitions : "lead_key"
    sellers ||--o{ seller_acquisitions : "seller_key"
```

## روابط Foreign Key

| جدول مبدأ | ستون | جدول مقصد | ستون مقصد |
|---|---|---|---|
| orders | customer_key | customers | customer_key |
| orders | customer_geography_key | geographies | geography_key |
| order_items | order_id | orders | order_id |
| order_items | product_key | products | product_key |
| order_items | seller_key | sellers | seller_key |
| payments | order_id | orders | order_id |
| payments | customer_key | customers | customer_key |
| payments | (order_id, customer_key) | orders | (order_id, customer_key) |
| reviews | order_id | orders | order_id |
| reviews | customer_key | customers | customer_key |
| reviews | (order_id, customer_key) | orders | (order_id, customer_key) |
| sellers | geography_key | geographies | geography_key |
| seller_acquisitions | lead_key | leads | lead_key |
| seller_acquisitions | seller_key | sellers | seller_key |

## کلیدهای Unique

| جدول | قید |
|---|---|
| customers | `customer_unique_id` |
| products | `product_id` |
| geographies | `(zip_code_prefix, city, state)` — `uq_geography_location` |
| sellers | `seller_id` |
| leads | `mql_id` |
| orders | `order_id` |
| orders | `(order_id, customer_key)` — `uq_orders_order_customer` |
| order_items | `(order_id, order_item_id)` — `uq_order_item` |
| payments | `(order_id, payment_sequential)` — `uq_order_payment` |
| seller_acquisitions | `lead_key` — `uq_acquisition_lead` |

## نکات مدل

- Grain هر جدول: `customers` به ازای `customer_unique_id`، `products` به ازای `product_id`، `geographies` به ازای ترکیب ZIP/City/State، `sellers` به ازای `seller_id`، `leads` به ازای `mql_id`، `orders` به ازای `order_id`، `order_items` به ازای `(order_id, order_item_id)`، `payments` به ازای `(order_id, payment_sequential)`، `reviews` به ازای هر رکورد Review منبع و `seller_acquisitions` به ازای `lead_key`.
- `review_id` عمداً Unique نیست؛ در داده خام تکرار دارد.
- `payments` و `reviews` هم FK مستقل به `customers` دارند و هم FK ترکیبی به `orders`، تا مشتری پرداخت/نظر با مشتری سفارش یکسان باشد.
- `orders.customer_id` شناسه رکورد مشتری در دیتاست خام است و FK نیست؛ با `customer_unique_id` اشتباه گرفته نشود.
- تمام ستون‌های `order_id` از نوع `CHAR(32)` با Charset/Collation یکسان (`utf8mb4_unicode_ci`) هستند.
- `sellers.geography_key` و `orders.customer_geography_key` می‌توانند NULL باشند؛ نبود تطبیق جغرافیایی باعث حذف رکورد نمی‌شود.
- `geographies.city` با Collation `utf8mb4_bin` ذخیره می‌شود تا ترکیب‌های خام شهری که فقط در اِکسانت تفاوت دارند (مثل `sao paulo` و `são paulo`) در یک ردیف ادغام نشوند و قید Unique روی `(zip_code_prefix, city, state)` داده خام را حفظ کند.
- داده مستقیماً از فایل‌های خام `Data/` خوانده می‌شود و فقط zero-pad کدپستی، یکسان‌سازی فاصله/حروف و تجمیع مختصات Geolocation انجام می‌شود.
- جدول `dim_date` حذف شده و هیچ ستون `date_key` در دیتابیس وجود ندارد؛ همه تاریخ‌ها `DATETIME` واقعی هستند.
- پایگاه داده هیچ ستون یا جدولی با پیشوند `dim_` یا `fact_` ندارد.
- سیاست حذف ستون‌های کم‌ارزش (`ETL/Column_policy.py`): ستون‌های با نسبت Null بالای ۸۵٪، مقدار غالب بالای ۹۹٪ یا مقادیر تقریباً همه‌صفر حذف می‌شوند؛ مگر اینکه در لیست محافظت‌شده باشند. حذف‌شده‌ها: `leads.has_company`, `leads.has_gtin`, `leads.average_stock`, `leads.declared_product_catalog_size`, `leads.lead_behaviour_profile`, `leads.lead_type`, `leads.business_type`, `leads.declared_monthly_revenue`.
- ستون‌های `leads.business_segment`, `seller_acquisitions.seller_key`, `seller_acquisitions.won_date`, `seller_acquisitions.sdr_id`, `seller_acquisitions.sr_id`, `reviews.review_comment_title` و `reviews.review_comment_message` با وجود Null بالا به‌خاطر ارزش تحلیلی محافظت شده‌اند.
- برای دیتابیس‌هایی که قبل از بازگرداندن عنوان نظرات ساخته شده‌اند، migration `migrations/001_add_review_comment_title.sql` را اجرا کنید.
