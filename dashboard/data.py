"""Read-only access to the existing Gold and Silver analysis layers."""
from pathlib import Path
import duckdb
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "processed" / "zippto.duckdb"


@st.cache_resource(show_spinner=False)
def connection():
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Analysis database not found: {DB_PATH}")
    return duckdb.connect(str(DB_PATH), read_only=True)


@st.cache_data(show_spinner="Loading analyzed project data…")
def load_data():
    con = connection()
    needed = {"gold_order_analysis", "gold_store_night_economics",
              "silver_experiment_assignment", "silver_customers"}
    found = {r[0] for r in con.execute("SHOW TABLES").fetchall()}
    if needed - found:
        raise RuntimeError(
            "DuckDB is missing analyzed objects: " + ", ".join(sorted(needed - found)))
    orders = con.execute("SELECT * FROM gold_order_analysis").fetchdf()
    stores = con.execute("SELECT * FROM gold_store_night_economics").fetchdf()
    assignments = con.execute("""SELECT e.customer_id, e.experiment_group, e.assigned_at, c.city
        FROM silver_experiment_assignment e LEFT JOIN silver_customers c USING(customer_id)""").fetchdf()
    for frame, columns in [(orders, ["order_date", "week_start", "created_at_ist"]), (stores, ["night_date"]), (assignments, ["assigned_at"])]:
        for col in columns:
            frame[col] = pd.to_datetime(frame[col])
    return orders, stores, assignments


def order_kpis(df):
    if df.empty:
        return dict(orders=0, gmv=0, aov=None, customers=0, repeat_rate=None, contribution=None, refunds=0, on_time=None)
    n = len(df)
    cc = df.groupby("customer_id").size()
    return dict(orders=n, gmv=df.gmv.sum(), aov=df.gmv.sum()/n, customers=df.customer_id.nunique(),
                repeat_rate=cc.ge(2).mean(), contribution=df.contribution_margin.sum(), refunds=df.refunded_gmv.sum(),
                on_time=df.delivered_minutes.le(df.promised_minutes).mean())
