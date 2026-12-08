# Power BI Dashboard

این پوشه داده‌های آماده و فایل داشبورد را نگه می‌دارد.

```text
BI/
├── Dasboard.pbix
├── Theme.json
├── analytics_bridge.py
├── results/
│   ├── stat_results.csv
│   └── ml_results.csv
├── images/
└── App/
```

`analytics_bridge.py` خروجی ذخیره‌شده‌ی این دو نوتبوک را می‌خواند:

- `Statistical Analysis/Hypothesis_Tests.ipynb`
- `ML/ml_models.ipynb`

اجرای دستی:

```powershell
python "BI/analytics_bridge.py"
```

---

## وضعیت فعلی داشبورد

صفحه‌ی `ML` ساخته شده، اما ویژوال‌های آن هنوز فیلتر `Section` و `Metric` ندارند. بدون این فیلترها، `Average of Value` مقدار Accuracy، MAE، تعداد مشتریان و کلمات را با هم مخلوط می‌کند. صفحه‌ی آماری هم باید از جدول `StatResults` ساخته شود.

برای درست کردن سریع:

1. جدول `StatResults` را از `BI/results/stat_results.csv` وارد کن.
2. در صفحه‌ی ML، برای هر ویژوال فیلتر `Section` و `Metric` بگذار.
3. برای KPIها از measureهای `MAX` استفاده کن، نه `Average`.
4. Cardهای Sentiment Accuracy، F1، RF R²، RF MAE، Silhouette و Customers را اضافه کن.

---

## اتصال Power BI

### روش ۱: Import CSV (ساده‌تر)

`Get Data → Text/CSV`:

```text
BI/results/stat_results.csv   →  نام جدول: StatResults
BI/results/ml_results.csv     →  نام جدول: MLResults
```

### روش ۲: Python Script

`Get Data → Python script`:

```python
import sys
sys.path.insert(0, r"C:\Users\Dell\Desktop\Bootcamp\FINAL PROJECT")
from BI.analytics_bridge import stat_results

dataset = stat_results()
```

برای ML:

```python
import sys
sys.path.insert(0, r"C:\Users\Dell\Desktop\Bootcamp\FINAL PROJECT")
from BI.analytics_bridge import ml_results

dataset = ml_results()
```

نام Queryها را `StatResults` و `MLResults` بگذار.

تنظیمات لازم:

```text
Options → Python scripting → Python home directory
```

مسیر Python همان محیط پروژه باشد. برای Python Query فقط `pandas` لازم است؛ برای Python Visual، `matplotlib` و `seaborn`.

---

## Page 1 — Statistical Insights

### KPI Cards

```dax
Voucher PValue =
CALCULATE(MAX(StatResults[PValue]), StatResults[Section] = "Voucher")

Voucher Effect =
CALCULATE(MAX(StatResults[EffectValue]), StatResults[Section] = "Voucher")

Distance Rho =
CALCULATE(
    MAX(StatResults[Value]),
    StatResults[Section] = "Distance",
    StatResults[Metric] = "Spearman rho"
)

Late Review Effect =
CALCULATE(MAX(StatResults[EffectValue]), StatResults[Section] = "Delivery")

Black Friday Gap =
VAR BF =
    CALCULATE(
        MAX(StatResults[Value]),
        StatResults[Section] = "Black Friday",
        StatResults[Item] = "Black Friday week",
        StatResults[Metric] = "Late rate"
    )
VAR Other =
    CALCULATE(
        MAX(StatResults[Value]),
        StatResults[Section] = "Black Friday",
        StatResults[Item] = "Other days",
        StatResults[Metric] = "Late rate"
    )
RETURN BF - Other
```

### Visuals

| Visual | Type | Fields / Filters |
|---|---|---|
| Hypothesis Summary | Table | `Item`, `Metric`, `Value`, `PValueText`, `Effect`, `EffectValue`, `CI_Low`, `CI_High`, `Conclusion` |
| Review Score: On-time vs Late | Clustered column | Axis: `Item`; Values: `Value`; Filter: `Section="Review Score"`, `Metric="Mean review score"` |
| 5-Star Share | Clustered column | Axis: `Item`; Values: `Value`; Filter: `Section="Review Score"`, `Metric="5-star share"` |
| Black Friday Late Rate | Clustered column | Axis: `Item`; Values: `Value`; Filter: `Section="Black Friday"`, `Metric="Late rate"` |
| Effect Sizes | Bar | Axis: `Section`; Values: `EffectValue` |

فیلتر جدول خلاصه:

```text
Welch t
Pearson r
Spearman rho
R-squared
Kruskal-Wallis H
Mann-Whitney U
Chi-square
```

---

## Page 2 — ML Insights

### KPI Cards

```dax
Sentiment Accuracy =
CALCULATE(
    MAX(MLResults[Value]),
    MLResults[Section] = "Sentiment",
    MLResults[Metric] = "Accuracy"
)

Sentiment F1 =
CALCULATE(
    MAX(MLResults[Value]),
    MLResults[Section] = "Sentiment",
    MLResults[Metric] = "F1"
)

Random Forest R2 =
CALCULATE(
    MAX(MLResults[Value]),
    MLResults[Section] = "Delivery Model",
    MLResults[Item] = "Random Forest",
    MLResults[Metric] = "R2",
    MLResults[Detail] = "Test"
)

Random Forest MAE =
CALCULATE(
    MAX(MLResults[Value]),
    MLResults[Section] = "Delivery Model",
    MLResults[Item] = "Random Forest",
    MLResults[Metric] = "MAE",
    MLResults[Detail] = "Test"
)

Silhouette =
CALCULATE(
    MAX(MLResults[Value]),
    MLResults[Section] = "Cluster Model",
    MLResults[Item] = "Final Model (K=4)"
)

Customers =
CALCULATE(
    MAX(MLResults[Value]),
    MLResults[Section] = "Summary",
    MLResults[Metric] = "Total"
)
```

### Visuals

| Visual | Type | Fields / Filters |
|---|---|---|
| Segment Profile | Matrix | Rows: `Item`; Columns: `Metric`; Values: `Value`; Filter: `Section="Segment"` |
| Segment Share | Donut | Legend: `Item`; Values: `Value`; Filter: `Section="Segment"`, `Metric="Percentage"` |
| Model Comparison | Matrix | Rows: `Item`; Columns: `Detail` → `Metric`; Values: `Value`; Filter: `Section="Delivery Model"` |
| Feature Importance | Bar | Axis: `Item`; Values: `Value`; Filter: `Section="Feature Importance"`; Top 10 |
| Priority | Matrix | Rows: `Item`; Columns: `Metric`; Values: `Value`; Filter: `Section="Priority"` |
| Top Words | Table | `Item`, `Metric`, `TextValue`; Filter: `Section="Words"` |
| Predictions | Matrix | Rows: `Item`; Columns: `Metric`; Values: `Value`; Filter: `Section="Predictions"` |

---

## نکات Refresh

- CSVها snapshot هستند؛ بعد از اجرای مجدد نوتبوک‌ها، `python "BI/analytics_bridge.py"` را اجرا کن.
- برای Python Query، مسیر پروژه باید ثابت بماند.
- برای Refresh در Power BI Service به Gateway و دسترسی به مسیر فایل‌ها نیاز است.
- اگر از CSV استفاده می‌کنی، بعد از تغییر CSV در Power BI گزینه‌ی Refresh را بزن.
