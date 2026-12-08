import importlib.util
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "Database Design"))

from dash import Dash, dcc, html, Input, Output
from ETL.Extract import extract_all

univariate_path = ROOT / "Statistical Analysis" / "Univariate.py"
univariate_spec = importlib.util.spec_from_file_location("univariate", univariate_path)
univariate_module = importlib.util.module_from_spec(univariate_spec)
univariate_spec.loader.exec_module(univariate_module)
numerical_plots = univariate_module.numerical_plots


data = extract_all()

app = Dash(__name__)


def get_numerical_columns(dataset_name):

    df = data[dataset_name]

    columns = df.select_dtypes(include="number").columns.tolist()

    return [
        {"label": col, "value": col}
        for col in columns
    ]


dataset_options = [
    {"label": name, "value": name}
    for name in data.keys()
]

first_dataset = next(
    (
        name for name in data
        if len(get_numerical_columns(name)) > 0
    ),
    None
)


app.layout = html.Div([

    html.H1("Olist EDA Dashboard"),

    html.Div([

        html.Label("Dataset"),

        dcc.Dropdown(
            id="dataset-filter",
            options=dataset_options,
            value=first_dataset,
            clearable=False
        ),

        html.Label("Numerical Column"),

        dcc.Dropdown(
            id="column-filter",
            options=get_numerical_columns(first_dataset),
            value=get_numerical_columns(first_dataset)[0]["value"],
            clearable=False
        )

    ], style={
        "width": "350px",
        "marginBottom": "30px"
    }),

    dcc.Graph(
        id="numerical-chart"
    )

], style={
    "padding": "30px",
    "fontFamily": "Arial"
})


@app.callback(
    Output("column-filter", "options"),
    Output("column-filter", "value"),
    Input("dataset-filter", "value")
)
def update_columns(selected_dataset):

    columns = get_numerical_columns(selected_dataset)

    selected_column = columns[0]["value"] if columns else None

    return columns, selected_column


@app.callback(
    Output("numerical-chart", "figure"),
    Input("dataset-filter", "value"),
    Input("column-filter", "value")
)
def update_chart(selected_dataset, selected_column):

    if not selected_dataset or not selected_column:
        return {}

    df = data[selected_dataset]

    return numerical_plots(df, selected_column)


if __name__ == "__main__":
    app.run(debug=True)