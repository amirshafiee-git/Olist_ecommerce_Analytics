import pandas as pd

PROTECTED_COLUMNS = {
    "customers": {
        "customer_key"
    },
    "products": {
        "product_key"
    },
    "sellers": {
        "seller_key"
    },
    "geographies": {
        "geography_key"
    },
    "leads": {
        "lead_key",
        "mql_id",
        "landing_page_id",
        "origin",
        "business_segment"
    },
    "orders": {
        "order_key",
        "order_id",
        "customer_id",
        "customer_key",
        "customer_geography_key",
        "purchase_date",
        "approved_date",
        "carrier_date",
        "delivered_date",
        "estimated_delivery_date",
        "order_status"
    },
    "order_items": {
        "order_item_key",
        "order_id",
        "order_item_id",
        "product_key",
        "seller_key"
    },
    "payments": {
        "payment_key",
        "order_id",
        "payment_sequential",
        "customer_key"
    },
    "reviews": {
        "review_key",
        "review_id",
        "order_id",
        "customer_key",
        "review_date",
        "answer_date",
        "review_score",
        "review_comment_title",
        "review_comment_message"
    },
    "seller_acquisitions": {
        "acquisition_key",
        "lead_key",
        "seller_key",
        "first_contact_date",
        "won_date",
        "is_converted",
        "sdr_id",
        "sr_id"
    }
}


def profile_column(series):
    non_null = series.dropna()
    numeric = pd.to_numeric(series, errors="coerce")

    return {
        "null_ratio": series.isna().mean(),
        "distinct": non_null.nunique(),
        "top_ratio": non_null.value_counts(normalize=True).iloc[0] if len(non_null) else 1.0,
        "non_zero_ratio": ((numeric.notna()) & (numeric != 0)).mean(),
        "numeric_ratio": numeric.notna().mean()
    }


def should_drop(profile, is_datetime, null_threshold=0.85, top_threshold=0.99, min_distinct=2, min_non_zero=0.01):
    if profile["null_ratio"] > null_threshold:
        return True, "null"

    if profile["distinct"] < min_distinct:
        return True, "constant"

    if profile["top_ratio"] > top_threshold:
        return True, "dominant"

    if (
        not is_datetime
        and profile["numeric_ratio"] > 0.9
        and profile["non_zero_ratio"] < min_non_zero
    ):
        return True, "mostly_zero"

    return False, "keep"


def profile_dataframe(df, table_name, **kwargs):
    protected = PROTECTED_COLUMNS.get(table_name, set())
    rows = []
    drop_columns = []

    for column in df.columns:
        profile = profile_column(df[column])
        is_datetime = pd.api.types.is_datetime64_any_dtype(df[column])

        if column in protected:
            decision, reason = False, "protected"
        else:
            decision, reason = should_drop(profile, is_datetime, **kwargs)

        rows.append({
            "table": table_name,
            "column": column,
            "null_ratio": profile["null_ratio"],
            "distinct": profile["distinct"],
            "top_ratio": profile["top_ratio"],
            "non_zero_ratio": profile["non_zero_ratio"],
            "drop": decision,
            "reason": reason
        })

        if decision:
            drop_columns.append(column)

    return pd.DataFrame(rows), drop_columns


def validate_dataframe(df, table_name, **kwargs):
    report, drop_columns = profile_dataframe(df, table_name, **kwargs)

    if drop_columns:
        issues = report[report["drop"]][["column", "reason"]].to_dict("records")
        raise ValueError(f"{table_name} has low-value columns: {issues}")
