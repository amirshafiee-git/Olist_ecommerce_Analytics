import json
import re
from io import StringIO
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
HYP_PATH = ROOT / "Statistical Analysis" / "Hypothesis_Tests.ipynb"
ML_PATH = ROOT / "ML" / "ml_models.ipynb"


def load_cells(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))["cells"]


def output_text(cell):
    parts = []
    for output in cell.get("outputs", []):
        if "text" in output:
            parts.append("".join(output["text"]))
        elif "data" in output and "text/plain" in output["data"]:
            parts.append("".join(output["data"]["text/plain"]))
    return "\n".join(parts)


def find_text(cells, source_contains=None, output_contains=None):
    for cell in cells:
        if cell.get("cell_type") != "code":
            continue
        source = "".join(cell.get("source", []))
        if source_contains is not None and source_contains not in source:
            continue
        text = output_text(cell)
        if output_contains is None or output_contains in text:
            return text
    return ""


def number(text, pattern, default=None):
    match = re.search(pattern, text)
    return float(match.group(1)) if match else default


def pvalue(text):
    return number(text, r"P-value:\s*([0-9.eE+\-]+)")


def confidence_interval(text):
    return (
        number(text, r"Lower Bound:\s*([\-0-9.]+)"),
        number(text, r"Upper Bound:\s*([\-0-9.]+)")
    )


def conclusion(text):
    if "Fail to reject H0" in text:
        return "Fail to reject H0"
    if "Reject H0" in text:
        return "Reject H0"
    return None


def pvalue_text(value):
    if value is None:
        return None
    if value < 0.0001:
        return "< 0.0001"
    return f"{value:.4f}"


def read_table(text):
    lines = [line.rstrip() for line in text.splitlines() if line.strip()]
    lines = [
        line for line in lines
        if not line.startswith(("C:\\", "Warning", "findfont", "Pandas"))
    ]
    return pd.read_fwf(StringIO("\n".join(lines)))


def table_with_item(text, header_label):
    frame = read_table(text)
    if "Unnamed: 0" in frame.columns:
        frame = frame.rename(columns={"Unnamed: 0": "item"})
    elif "item" not in frame.columns:
        frame = frame.rename(columns={frame.columns[0]: "item"})
    if "item" in frame.columns:
        frame = frame[frame["item"].astype(str).str.strip() != header_label]
    frame = frame.dropna(how="all")
    return frame


def add_row(rows, page, section, item, metric, value=None, p_value=None,
            effect=None, effect_value=None, ci_low=None, ci_high=None,
            conclusion_text=None, detail=None, text_value=None):
    rows.append({
        "Page": page,
        "Section": section,
        "Item": item,
        "Metric": metric,
        "Value": value,
        "PValue": p_value,
        "PValueText": pvalue_text(p_value),
        "Effect": effect,
        "EffectValue": effect_value,
        "CI_Low": ci_low,
        "CI_High": ci_high,
        "Conclusion": conclusion_text,
        "Detail": detail,
        "TextValue": text_value
    })


def stat_results():
    cells = load_cells(HYP_PATH)
    rows = []

    voucher_text = find_text(cells, "ttest_ind", "Welch's T-statistic")
    voucher_effect = find_text(cells, "cohens_d", "Cohen's d")
    voucher_ci = find_text(cells, "bootstrap_difference_ci", "Lower Bound")
    voucher_p = pvalue(voucher_text)
    voucher_low, voucher_high = confidence_interval(voucher_ci)
    voucher_mean_diff = number(voucher_effect, r"Mean Difference:\s*([\-0-9.]+)")
    add_row(
        rows, "Statistical Insights", "Voucher", "Voucher vs No Voucher", "Welch t",
        number(voucher_text, r"Welch's T-statistic:\s*([\-0-9.]+)"),
        voucher_p, "Cohen's d",
        number(voucher_effect, r"Cohen's d:\s*([\-0-9.]+)"),
        voucher_low, voucher_high, conclusion(voucher_text),
        f"Mean difference {voucher_mean_diff}"
    )

    distance_text = find_text(cells, "distance_test_data", "Pearson Correlation")
    distance_ci = find_text(cells, "stats.bootstrap", "Lower Bound")
    distance_low, distance_high = confidence_interval(distance_ci)
    add_row(
        rows, "Statistical Insights", "Distance", "Distance vs Freight", "Pearson r",
        number(distance_text, r"Pearson Correlation:\s*([\-0-9.]+)"),
        pvalue(distance_text), None, None, None, None, conclusion(distance_text),
        "Sample 93,646"
    )
    add_row(
        rows, "Statistical Insights", "Distance", "Distance vs Freight", "Spearman rho",
        number(distance_text, r"Spearman Correlation:\s*([\-0-9.]+)"),
        pvalue(distance_text), None, None, distance_low, distance_high,
        conclusion(distance_text), "Sample 93,646"
    )
    simple_ols = find_text(cells, "freight_value ~ distance_km", "R-squared:")
    multiple_ols = find_text(cells, "product_weight_g + product_volume_cm3", "R-squared:")
    add_row(
        rows, "Statistical Insights", "Distance", "Simple OLS", "R-squared",
        number(simple_ols, r"R-squared:\s*([\-0-9.]+)")
    )
    add_row(
        rows, "Statistical Insights", "Distance", "Multiple OLS", "R-squared",
        number(multiple_ols, r"R-squared:\s*([\-0-9.]+)")
    )

    kruskal_text = find_text(cells, "stats.kruskal", "Kruskal-Wallis")
    add_row(
        rows, "Statistical Insights", "Payment", "Payment Type vs Revenue",
        "Kruskal-Wallis H",
        number(kruskal_text, r"Kruskal-Wallis Statistic:\s*([\-0-9.]+)"),
        pvalue(kruskal_text), "Eta squared",
        number(kruskal_text, r"Eta Squared:\s*([\-0-9.]+)"),
        None, None, conclusion(kruskal_text)
    )

    installment_text = find_text(cells, "installment_data", "Spearman Correlation")
    installment_ci = find_text(cells, "installment_data", "Lower Bound")
    installment_low, installment_high = confidence_interval(installment_ci)
    add_row(
        rows, "Statistical Insights", "Installments", "Installments vs Payment",
        "Spearman rho",
        number(installment_text, r"Spearman Correlation:\s*([\-0-9.]+)"),
        pvalue(installment_text), None, None, installment_low, installment_high,
        conclusion(installment_text)
    )

    mann_text = find_text(cells, "mannwhitneyu", "Mann-Whitney")
    cliff_text = find_text(cells, "cliffs_delta", "Cliff's Delta")
    delivery_ci = find_text(cells, "on_time", "Lower Bound")
    delivery_low, delivery_high = confidence_interval(delivery_ci)
    delivery_mean_diff = number(cliff_text, r"Mean Difference:\s*([\-0-9.]+)")
    add_row(
        rows, "Statistical Insights", "Delivery", "Late vs On-time Review",
        "Mann-Whitney U",
        number(mann_text, r"Mann-Whitney U Statistic:\s*([\-0-9.]+)"),
        pvalue(mann_text), "Cliff's delta",
        number(cliff_text, r"Cliff's Delta:\s*([\-0-9.]+)"),
        delivery_low, delivery_high, conclusion(mann_text),
        f"Mean difference {delivery_mean_diff}"
    )

    review_group_text = find_text(cells, "same_wait.groupby", "On time")
    review_groups = table_with_item(review_group_text, "group")
    for _, row in review_groups.iterrows():
        add_row(
            rows, "Statistical Insights", "Review Score", str(row["item"]).strip(),
            "Mean review score", float(row["mean"])
        )
    star_text = find_text(cells, "score_table = pd.crosstab", "review_score")
    star_groups = table_with_item(star_text, "group")
    for _, row in star_groups.iterrows():
        value_5 = row.get("5.0")
        add_row(
            rows, "Statistical Insights", "Review Score", str(row["item"]).strip(),
            "5-star share", float(value_5) if pd.notna(value_5) else None
        )

    black_friday_text = find_text(cells, "period_data", "Late_Rate")
    black_friday_rows = {}
    for label, pattern in {
        "Black Friday week": r"Black Friday week\s+(\d+)\s+(\d+)\s+([0-9.]+)",
        "Other days": r"Other days\s+(\d+)\s+(\d+)\s+([0-9.]+)"
    }.items():
        match = re.search(pattern, black_friday_text)
        if match:
            black_friday_rows[label] = float(match.group(3))
            add_row(
                rows, "Statistical Insights", "Black Friday", label, "Late rate",
                float(match.group(3)), detail=f"Orders {match.group(1)}, late {match.group(2)}"
            )
    black_friday_ci = find_text(cells, "black_friday_late", "Black Friday Week Late Rate")
    chi_text = find_text(cells, "Chi-square Statistic", "Chi-square Statistic")
    cramer_text = find_text(cells, "cramers_v", "Cramer's V")
    add_row(
        rows, "Statistical Insights", "Black Friday", "Black Friday vs Other days",
        "Chi-square",
        number(chi_text, r"Chi-square Statistic:\s*([\-0-9.]+)"),
        pvalue(chi_text), "Cramer's V",
        number(cramer_text, r"Cramer's V:\s*([\-0-9.]+)"),
        number(black_friday_ci, r"Lower Bound:\s*([\-0-9.]+)"),
        number(black_friday_ci, r"Upper Bound:\s*([\-0-9.]+)"),
        conclusion(chi_text),
        f"Late {black_friday_rows.get('Black Friday week')}% vs {black_friday_rows.get('Other days')}%"
    )

    return pd.DataFrame(rows)


def segment_names(cells):
    source = ""
    for cell in cells:
        text = "".join(cell.get("source", []))
        if "segment_names =" in text:
            source = text
            break
    return {
        int(cluster): name
        for cluster, name in re.findall(r"(\d+):\s*\"([^\"]+)\"", source)
    }


def ml_results():
    cells = load_cells(ML_PATH)
    rows = []
    names = segment_names(cells)

    cluster_text = find_text(cells, "cluster_summary = rfm.groupby", "Customers")
    cluster_frame = table_with_item(cluster_text, "Cluster")
    for _, row in cluster_frame.iterrows():
        cluster = int(row["item"])
        segment = names.get(cluster, f"Cluster {cluster}")
        for metric, column in [
            ("Customers", "Customers"),
            ("Recency", "Recency"),
            ("Frequency", "Frequency"),
            ("Monetary", "Monetary"),
            ("Percentage", "Percentage")
        ]:
            value = row.get(column)
            add_row(
                rows, "ML Insights", "Segment", segment, metric,
                float(value) if pd.notna(value) else None
            )

    total_customers = cluster_frame["Customers"].sum() if "Customers" in cluster_frame else None
    add_row(rows, "ML Insights", "Summary", "Customers", "Total",
            float(total_customers) if pd.notna(total_customers) else None)

    silhouette_text = find_text(cells, "baseline_model", "Test Silhouette")
    for label, pattern in {
        "Baseline (K=2)": r"Baseline \(K=2\)\s+([0-9.]+)",
        "Final Model (K=4)": r"Final Model \(K=4\)\s+([0-9.]+)"
    }.items():
        value = number(silhouette_text, pattern)
        if value is not None:
            add_row(
                rows, "ML Insights", "Cluster Model", label,
                "Silhouette", value
            )

    for detail, text in [
        ("Validation", find_text(cells, "validation_results", "MAE")),
        ("Test", find_text(cells, "test_predictions", "MAE"))
    ]:
        frame = table_with_item(text, "")
        for _, row in frame.iterrows():
            model = str(row["item"]).strip()
            for metric in ["MAE", "RMSE", "R2"]:
                value = row.get(metric)
                add_row(
                    rows, "ML Insights", "Delivery Model", model, metric,
                    float(value) if pd.notna(value) else None, detail=detail
                )

    feature_text = find_text(cells, '.sort_values("importance"', "importance")
    feature_frame = read_table(feature_text)
    for _, row in feature_frame.iterrows():
        add_row(
            rows, "ML Insights", "Feature Importance",
            str(row["feature"]).strip(), "Importance", float(row["importance"])
        )

    sentiment_text = find_text(cells, "accuracy_score", "Accuracy")
    for metric, pattern in {
        "Accuracy": r"Accuracy:\s*([0-9.]+)%",
        "Precision": r"Precision:\s*([0-9.]+)%",
        "Recall": r"Recall:\s*([0-9.]+)%",
        "F1": r"F1 Score:\s*([0-9.]+)%"
    }.items():
        add_row(
            rows, "ML Insights", "Sentiment", "Logistic Regression", metric,
            number(sentiment_text, pattern)
        )

    review_text = find_text(cells, "Reviews with text", "Unhappy share")
    add_row(
        rows, "ML Insights", "Sentiment", "Reviews with text", "Count",
        number(review_text, r"Reviews with text:\s*(\d+)")
    )
    add_row(
        rows, "ML Insights", "Sentiment", "Reviews with text", "Unhappy share",
        number(review_text, r"Unhappy share:\s*([0-9.]+)")
    )

    priority_text = find_text(cells, 'test["priority"]', "unhappy_pct")
    priority_frame = table_with_item(priority_text, "priority")
    for _, row in priority_frame.iterrows():
        priority = str(row["item"]).strip()
        for metric, column in [
            ("Tickets", "tickets"),
            ("Mean score", "mean_score"),
            ("Unhappy %", "unhappy_pct")
        ]:
            value = row.get(column)
            add_row(
                rows, "ML Insights", "Priority", priority, metric,
                float(value) if pd.notna(value) else None
            )

    words_text = find_text(cells, "unhappy_words", "happy_words")
    words_frame = read_table(words_text)
    for _, row in words_frame.iterrows():
        rank = int(row.iloc[0]) + 1
        add_row(
            rows, "ML Insights", "Words", f"Rank {rank}", "Unhappy word",
            text_value=str(row["unhappy_words"]).strip()
        )
        add_row(
            rows, "ML Insights", "Words", f"Rank {rank}", "Happy word",
            text_value=str(row["happy_words"]).strip()
        )

    prediction_text = find_text(cells, "loaded_model.predict", "predicted_days")
    prediction_frame = read_table(prediction_text)
    for _, row in prediction_frame.iterrows():
        item = str(row.iloc[0]).strip()
        for metric, column in [
            ("Company estimate", "company_estimate"),
            ("Predicted days", "predicted_days"),
            ("Actual days", "actual_days")
        ]:
            value = row.get(column)
            add_row(
                rows, "ML Insights", "Predictions", item, metric,
                float(value) if pd.notna(value) else None
            )

    return pd.DataFrame(rows)


def main():
    output = Path(__file__).resolve().parent / "results"
    output.mkdir(exist_ok=True)
    stat_results().to_csv(output / "stat_results.csv", index=False, encoding="utf-8-sig")
    ml_results().to_csv(output / "ml_results.csv", index=False, encoding="utf-8-sig")
    print("written", output)


if __name__ == "__main__":
    main()
