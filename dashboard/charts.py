"""Reusable interactive Plotly charts."""
import plotly.express as px
import plotly.graph_objects as go

PALETTE = ["#0f766e", "#172554", "#d97706", "#dc2626"]

def line(data, x, y, color=None, title="", y_title=""):
    fig = px.line(data, x=x, y=y, color=color, markers=True, title=title, color_discrete_sequence=PALETTE)
    fig.update_layout(template="plotly_white", margin=dict(l=10,r=10,t=54,b=10), xaxis_title=None, yaxis_title=y_title, legend_title=None, hovermode="x unified")
    return fig

def bar(data, x, y, color=None, title="", y_title=""):
    fig = px.bar(data, x=x, y=y, color=color, title=title, color_discrete_sequence=PALETTE, text_auto=".2s")
    fig.update_layout(template="plotly_white", margin=dict(l=10,r=10,t=54,b=10), xaxis_title=None, yaxis_title=y_title, legend_title=None)
    return fig

def waterfall(labels, values, title):
    fig = go.Figure(go.Waterfall(x=labels, y=values, measure=["relative"]*(len(values)-1)+["total"], connector={"line":{"color":"#94a3b8"}}, increasing={"marker":{"color":PALETTE[0]}}, decreasing={"marker":{"color":PALETTE[3]}}, totals={"marker":{"color":PALETTE[1]}}))
    fig.update_layout(title=title, template="plotly_white", margin=dict(l=10,r=10,t=54,b=10), yaxis_title="₹", showlegend=False)
    return fig
