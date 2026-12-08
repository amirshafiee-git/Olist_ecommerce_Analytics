import numpy as np
import scipy.stats as sps
from plotly.subplots import make_subplots
import pandas as pd
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Database Design"))
from ETL.Extract import extract_all
from plotly import express as px
data = Path('Data')


data = extract_all()


def numerical_plots(data , col):
    def violin(data , col):
        fig = px.violin(data, x=col , box=True , points= 'outliers',
                        color_discrete_sequence=["#385986"] )
        fig.update_traces(
                box_fillcolor="lightgrey",
                box_line_color='#B4535A',
                opacity= 0.6,
                marker=dict(
                        size=11,
                        opacity=0.6,
                        line=dict(width=0),
                    )

            )
        return fig


    def hist_with_normal(data , col):
        mu, sigma = data[col].mean(), data[col].std()
        fig = px.histogram(data[col], nbins=30, histnorm="probability density",
                           color_discrete_sequence=["#385986"], title="Histogram + Fitted Normal")

        x = np.linspace(data[col].min(), data[col].max(), 200)
        pdf = sps.norm.pdf(x, loc=mu, scale=sigma)

        fig.add_scatter(x=x, y=pdf, mode="lines",
            line=dict(color="#B4535A", width=3), name=f"Normal (μ={mu:.2f}, σ={sigma:.2f})")

        fig.update_layout(xaxis_title=data[col].name, yaxis_title="Density", bargap=0.05, template="plotly_white", title_x=0.5)
        return fig


    def qq_plot(data ,col):
        (osm , osr) , (slope , intercept, r)=sps.probplot(x= data[col])
        fig = px.scatter(x=osm,y=osr , color_discrete_sequence=["#385986"])
        x_line = np.linspace(min(osm), max(osm), 100)
        fig.add_scatter(x= x_line, y = slope * x_line + intercept,
                         mode= 'lines' ,line=dict(color="#B4535A", width=2), name="Reference")
        return fig


    fig = make_subplots(rows=1, cols=3, subplot_titles=("Violin Plot", "Histogram + Normal", "Q-Q Plot"))

    fig1 = violin(data, col)
    fig2 = hist_with_normal(data, col)
    fig3 = qq_plot(data, col)

    for trace in fig1.data:
        trace.showlegend = False
        fig.add_trace(trace, row=1, col=1)

    for trace in fig2.data:
        trace.showlegend = True
        fig.add_trace(trace, row=1, col=2)

    for trace in fig3.data:
        trace.showlegend = False
        fig.add_trace(trace, row=1, col=3)


    fig.update_layout(title=f"Numerical Analysis — {col}", title_x=0.5,
        template="plotly_white",
        bargap=0.05,
        legend=dict(
        x=0.44,
        y=-0.29,
        font=dict(
                    family="Arial",
                    size=10,
                    color="#334155"
                )))


    return fig
