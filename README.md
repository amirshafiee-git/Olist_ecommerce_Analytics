# Brazilian E-Commerce Analytics

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-8-4479A1?logo=mysql&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?logo=powerbi&logoColor=black)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white)

پروژه‌ی پایان‌دوره‌ی تحلیل داده روی دیتاست **Olist Brazilian E-Commerce**؛ از طراحی دیتابیس و ETL تا تحلیل اکتشافی، آزمون فرضیه، مدل‌سازی ماشین‌لرنینگ و داشبورد Power BI.

---

## این پروژه چه کاری انجام می‌دهد؟

- داده‌های خام Olist را به یک **مدل ستاره‌ای** در MySQL منتقل می‌کند.
- کیفیت داده، فروش، پرداخت، تحویل، نظرات و Leadها را تحلیل می‌کند.
- فرضیه‌های کلیدی کسب‌وکار را با آزمون‌های آماری و اندازه‌ی اثر بررسی می‌کند.
- سه مدل اصلی می‌سازد: **segmentation مشتریان با KMeans**، **تحلیل احساسات نظرات** و **پیش‌بینی زمان تحویل**.
- نتایج را در یک داشبورد Power BI با صفحات فروش، مشتری، فروشنده، پرداخت، نظرات، Leadها و ML نمایش می‌دهد.

---

## ساختار پروژه

```text
FINAL PROJECT/
├── Database Design/
│   ├── Config/                 # اتصال به MySQL از روی .env
│   ├── Data/                   # داده‌های خام Olist
│   ├── ETL/                    # Extract / Transform / Load
│   ├── Models/                 # مدل‌های SQLAlchemy
│   ├── migrations/             # تغییرات اسکیمای دیتابیس
│   ├── create_schema.py
│   └── ERD.md
├── EDA/
│   ├── EDA.ipynb                # تحلیل اکتشافی مستقل
│   └── __init__.py
├── Statistical Analysis/
│   ├── Financial_Statistical_Analysis.ipynb
│   ├── Hypothesis_Tests.ipynb
│   └── Univariate.py
├── ML/
│   └── ml_models.ipynb
├── BI/
│   ├── Dasboard.pbix
│   ├── Theme.json
│   ├── analytics_bridge.py     # پل بین نوتبوک‌ها و Power BI
│   ├── results/                # CSVهای آماده‌ی Power BI
│   ├── images/                 # نمودارهای README
│   ├── App/                    # داشبورد Dash (اختیاری)
│   └── README.md               # راهنمای داشبورد
├── .env.example
├── requirements.txt
└── README.md
```

---

## معماری

```mermaid
flowchart LR
    A[Olist CSV<br/>Database Design/Data] --> B[ETL<br/>Transform + Validate]
    B --> C[(MySQL<br/>Star Schema)]
    C --> D[EDA<br/>Financial Analysis]
    C --> E[Statistical Analysis<br/>Hypothesis Tests]
    C --> F[ML<br/>Segmentation + Sentiment + Delivery]
    D --> G[BI/analytics_bridge.py]
    E --> G
    F --> G
    G --> H[Power BI<br/>Dashboard]
```

---

## شروع سریع

### ۱) محیط پایتون

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### ۲) تنظیم دیتابیس

```powershell
Copy-Item .env.example .env
```

داخل `.env`:

```text
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=brazilian_ecommerce_dw
```

### ۳) ساخت اسکیما و بارگذاری داده

```powershell
python "Database Design/create_schema.py"
python "Database Design/ETL/Load_dimensions.py"
python "Database Design/ETL/Load_facts.py"
```

اگر جدول `reviews` از قبل ساخته شده و ستون `review_comment_title` را ندارد:

```powershell
mysql -u root -p brazilian_ecommerce_dw < "Database Design/migrations/001_add_review_comment_title.sql"
```

### ۴) اجرای تحلیل‌ها

```powershell
python -m nbconvert --to notebook --execute --inplace "Statistical Analysis/Financial_Statistical_Analysis.ipynb"
python -m nbconvert --to notebook --execute --inplace "Statistical Analysis/Hypothesis_Tests.ipynb"
python -m nbconvert --to notebook --execute --inplace "ML/ml_models.ipynb"
python -m nbconvert --to notebook --execute --inplace "EDA/EDA.ipynb"
```
```

### ۵) ساخت داده‌های Power BI

```powershell
python "BI/analytics_bridge.py"
```

خروجی:

```text
BI/results/stat_results.csv
BI/results/ml_results.csv
```

راهنمای کامل صفحات و DAX در [`BI/README.md`](BI/README.md) آمده است.

---

## نوتبوک‌ها

| نوتبوک | مسیر | خروجی اصلی |
|---|---|---|
| تحلیل اکتشافی | `EDA/EDA.ipynb` | بررسی اولیه و نمودارهای EDA |
| تحلیل مالی و آماری | `Statistical Analysis/Financial_Statistical_Analysis.ipynb` | کیفیت داده، فروش، پرداخت، تحویل، نظرات |
| آزمون فرضیه | `Statistical Analysis/Hypothesis_Tests.ipynb` | p-value، اندازه‌ی اثر، CI |
| ماشین‌لرنینگ | `ML/ml_models.ipynb` | Segmentation، Sentiment، Delivery Regression |

---

## نتایج کلیدی

### داده

| شاخص | مقدار |
|---|---:|
| سفارش‌ها | ۹۹,۴۴۱ |
| سفارش‌های تحویل‌شده | ۹۶,۴۷۸ |
| مشتریان | ۹۶,۰۹۶ |
| فروشندگان | ۳,۰۹۵ |
| Leadها | ۸,۰۰۰ |
| نظرات | ۹۹,۲۲۴ |

### آزمون فرضیه

| موضوع | نتیجه |
|---|---|
| ووچر و درآمد | میانگین ۱۰۹.۸۲ در برابر ۱۳۸.۱۲؛ **−۲۰.۵٪**؛ p دوطرفه **۱.۸۸e−24**؛ Cohen's d = **−۰.۱۳۵** |
| فاصله و کرایه | Pearson = **۰.۳۹۷**؛ Spearman = **۰.۶۴۸** |
| رگرسیون کرایه | R² ساده = **۰.۱۵۵**؛ R² چندمتغیره = **۰.۵۵۷** |
| نوع پرداخت | Kruskal-Wallis H = **۹۲۷**؛ p < 0.001؛ eta² = **۰.۰۰۹۶** (اثر ناچیز) |
| تحویل دیرهنگام و امتیاز | میانگین **۳.۰۳** در برابر **۴.۲۴**؛ Cliff's delta = **۰.۴۱۸**؛ p ≈ **۳.۵e−101** |
| بلک‌فرایدی | دیرکرد **۱۷.۳٪** در برابر **۷.۰٪**؛ اختلاف **۱۰.۳ واحد درصد**؛ Cramer's V = **۰.۱۳۷** |

> ووچر و بلک‌فرایدی به‌صورت **رابطه‌ی آماری** گزارش شده‌اند، نه علیت.

### ماشین‌لرنینگ

| مدل | نتیجه |
|---|---|
| KMeans (K=4) | Test Silhouette = **۰.۳۹۶**؛ ۴ سگمنت |
| Sentiment (Logistic Regression) | Accuracy **۸۹.۳٪**؛ Precision **۷۵.۱٪**؛ Recall **۹۳.۲٪**؛ F1 **۸۳.۲٪** |
| Delivery (Random Forest) | MAE **۴.۸۰**؛ RMSE **۸.۰۵**؛ R² **۰.۳۰** |
| Baseline میانه | MAE **۶.۱۲** |

> K=2 از نظر silhouette بهتر است (۰.۷۰۷) اما توزیع آن ۹۷٪ / ۳٪ و برای کسب‌وکار غیرقابل استفاده است؛ K=4 برای تفسیر انتخاب شده است.

---

## نمودارها

### درآمد با ووچر و بدون ووچر

![Voucher revenue](BI/images/voucher_revenue.png)

### رابطه‌ی فاصله و کرایه

![Distance and freight](BI/images/distance_freight.png)

### انتخاب تعداد خوشه

![Cluster selection](BI/images/cluster_selection.png)

### سگمنت‌های مشتریان

![Customer segments](BI/images/customer_segments.png)

### ماتریس درهم‌ریختگی Sentiment

![Sentiment confusion matrix](BI/images/sentiment_confusion_matrix.png)

### کلمات مرتبط با نظرات ناراضی

![Sentiment word cloud](BI/images/sentiment_wordcloud.png)

### امتیاز نظر در برابر تأخیر تحویل

![Delivery delay curve](BI/images/delay_curve.png)

### نرخ دیرکرد ماهانه

![Monthly late rate](BI/images/monthly_late_rate.png)

---

## مدل داده

مدل ستاره‌ای با کلیدهای Surrogate، Foreign Key واقعی و بدون جدول `dim_date` مصنوعی. جزئیات کامل در [`Database Design/ERD.md`](Database%20Design/ERD.md).

![Database schema](BI/images/database_schema.jpg)

---

## داشبورد Power BI

فایل اصلی: [`BI/Dasboard.pbix`](BI/Dasboard.pbix)

صفحات موجود:

```text
Overview
Sales & Product
Customers & Geo
Sellers
Payments
Reviews
Leads & Aquisition
ML
```

راهنمای ساخت صفحه‌ی آماری، فیلترهای صفحه‌ی ML و اندازه‌های DAX:

[`BI/README.md`](BI/README.md)

---

## نکات بازتولید

- نتایج ذخیره‌شده در نوتبوک‌ها **snapshot** هستند؛ بعد از تغییر دیتابیس، نوتبوک‌ها را دوباره اجرا کنید.
- `ML/ml_models.ipynb` از `review_comment_title` و `review_comment_message` استفاده می‌کند؛ هر دو ستون باید در جدول `reviews` موجود باشند.
- برای ارزیابی واقعی مدل تحویل، split زمانی بهتر از split تصادفی است.
- `BI/analytics_bridge.py` خروجی نوتبوک‌ها را می‌خواند و مدل‌ها را دوباره train نمی‌کند.
- برای Refresh در Power BI Service به Gateway و دسترسی به مسیر فایل‌ها نیاز است.

---

## منبع داده

دیتاست عمومی [Olist Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) شامل سفارش‌ها، محصولات، فروشندگان، پرداخت‌ها، نظرات و Leadهای بازاریابی.
