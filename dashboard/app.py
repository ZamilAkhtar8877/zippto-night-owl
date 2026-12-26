from charts import line, bar, waterfall
from data import load_data, order_kpis
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))

st.set_page_config(page_title="Zippto Night Owl | Analytics",
                   page_icon="🌙", layout="wide")
st.markdown("""<style>
.block-container{padding-top:1.3rem;max-width:1500px}
[data-testid='stMetric']{background:white;border:1px solid #e5eaf1;border-radius:14px;padding:15px 18px}
[data-testid='stMetricLabel']{color:#64748b}[data-testid='stMetricValue']{color:#172554}
section[data-testid='stSidebar']{background:#f7f9fc}
@media(max-width:700px){.block-container{padding:1rem .7rem}}
</style>""", unsafe_allow_html=True)


def money(v, d=0):
    return "Unavailable" if v is None or pd.isna(v) else f"₹{v:,.{d}f}"


def pct(v):
    return "Unavailable" if v is None or pd.isna(v) else f"{v:.1%}"


def metrics(items):
    cols = st.columns(len(items))
    for col, (label, value) in zip(cols, items):
        col.metric(label, value)


try:
    all_orders, all_stores, all_assignments = load_data()
except Exception as exc:
    st.error(f"Could not load analyzed data: {exc}")
    st.caption(
        "Expected data/processed/zippto.duckdb with existing Gold and Silver analysis objects.")
    st.stop()

st.sidebar.markdown("# 🌙 Zippto Night Owl")
st.sidebar.caption("Night-time delivery • Business analytics")
page = st.sidebar.radio("Navigate", ["Executive overview", "Night operations",
                        "Unit economics", "A/B experiment"], label_visibility="collapsed")
st.sidebar.divider()
st.sidebar.subheader("Global filters")
cities = sorted(all_orders.city.dropna().unique())
city_sel = st.sidebar.multiselect("City", cities, default=cities)
d0, d1 = all_orders.order_date.min().date(), all_orders.order_date.max().date()
dr = st.sidebar.date_input("Order date", (d0, d1), min_value=d0, max_value=d1)
start, end = dr if isinstance(dr, tuple) and len(dr) == 2 else (dr, dr)
bands = sorted(all_orders.hour_band.dropna().unique())
band_sel = st.sidebar.multiselect("Hour band", bands, default=bands)
groups = sorted(all_assignments.experiment_group.dropna().unique())
group_sel = st.sidebar.multiselect("Experiment group", groups, default=groups)
weeks = sorted(all_orders.week_start.dropna().dt.date.unique())
week_sel = st.sidebar.multiselect(
    "Week starting", weeks, default=weeks, format_func=lambda x: x.strftime("%d %b %Y"))
orders = all_orders[all_orders.city.isin(city_sel) & all_orders.order_date.dt.date.between(
    start, end) & all_orders.hour_band.isin(band_sel) & all_orders.week_start.dt.date.isin(week_sel)].copy()
if len(group_sel) < len(groups):
    orders = orders[orders.experiment_group.isin(group_sel)]
night = orders[orders.order_hour.between(0, 3)].copy()
store_week = all_stores.night_date.dt.to_period("W-SUN").dt.start_time.dt.date
stores = all_stores[all_stores.city.isin(city_sel) & all_stores.night_date.dt.date.between(
    start, end) & store_week.isin(week_sel)].copy()
assignments = all_assignments[all_assignments.city.isin(
    city_sel) & all_assignments.experiment_group.isin(group_sel)].copy()
st.title(page)
st.caption("Existing analyzed results • INR • Night = 00:00–03:59 IST")

if page == "Executive overview":
    k = order_kpis(orders)
    metrics([("Delivered orders", f"{k['orders']:,}"), ("Total GMV", money(
        k["gmv"])), ("Average order value", money(k["aov"])), ("Customers", f"{k['customers']:,}")])
    metrics([("Repeat customer rate", pct(k["repeat_rate"])), ("Contribution", money(
        k["contribution"])), ("Refund amount", money(k["refunds"])), ("On-time delivery", pct(k["on_time"]))])
    if orders.empty:
        st.info("No records match the current filters.")
    else:
        daily = orders.groupby("order_date", as_index=False).agg(
            orders=("order_id", "count"), gmv=("gmv", "sum"))
        weekly = orders.groupby("week_start", as_index=False).agg(
            orders=("order_id", "count"), gmv=("gmv", "sum"))
        a, b = st.columns(2)
        a.plotly_chart(line(daily, "order_date", "orders",
                       title="Daily delivered orders", y_title="Orders"), width="stretch")
        b.plotly_chart(line(weekly, "week_start", "orders",
                       title="Weekly delivered orders", y_title="Orders"), width="stretch")
        a, b = st.columns(2)
        a.plotly_chart(line(weekly, "week_start", "gmv",
                       title="Weekly GMV", y_title="₹ GMV"), width="stretch")
        city = orders.groupby("city", as_index=False).agg(
            orders=("order_id", "count"))
        b.plotly_chart(bar(city, "city", "orders",
                       title="Orders by city", y_title="Orders"), width="stretch")
        a, b = st.columns(2)
        hour = orders.groupby("order_hour", as_index=False).agg(
            orders=("order_id", "count"))
        a.plotly_chart(bar(hour, "order_hour", "orders",
                       title="Orders by hour (IST)", y_title="Orders"), width="stretch")
        dist = orders.groupby("customer_id").size().rename("orders").reset_index(
        ).groupby("orders", as_index=False).agg(customers=("customer_id", "count"))
        b.plotly_chart(bar(dist, "orders", "customers",
                       title="Customer order distribution", y_title="Customers"), width="stretch")

elif page == "Night operations":
    k = order_kpis(night)
    metrics([("Night orders", f"{k['orders']:,}"), ("Night-time GMV", money(k["gmv"])), ("Night-time AOV", money(
        k["aov"])), ("Night customers", f"{k['customers']:,}"), ("On-time delivery", pct(k["on_time"]))])
    if night.empty:
        st.info("No records match the current filters.")
    else:
        hour = night.groupby("order_hour", as_index=False).agg(
            orders=("order_id", "count"))
        city = night.groupby("city", as_index=False).agg(
            orders=("order_id", "count"))
        a, b = st.columns(2)
        a.plotly_chart(bar(hour, "order_hour", "orders",
                       title="Orders by night hour (IST)", y_title="Orders"), width="stretch")
        b.plotly_chart(bar(city, "city", "orders",
                       title="City-wise night demand", y_title="Orders"), width="stretch")
        weekly = night.groupby("week_start", as_index=False).agg(
            orders=("order_id", "count"))
        st.plotly_chart(line(weekly, "week_start", "orders",
                        title="Weekly night orders", y_title="Orders"), width="stretch")
        perf = night.groupby("city", as_index=False).agg(on_time=("order_id", lambda ids: (
            night.loc[ids.index, "delivered_minutes"] <= night.loc[ids.index, "promised_minutes"]).mean()))
        st.plotly_chart(bar(perf, "city", "on_time", title="Delivery performance by city",
                        y_title="On-time rate"), width="stretch")
        comp = orders.groupby("hour_band", as_index=False).agg(orders=("order_id", "count"), gmv=("gmv", "sum"), on_time=(
            "order_id", lambda ids: (orders.loc[ids.index, "delivered_minutes"] <= orders.loc[ids.index, "promised_minutes"]).mean()))
        st.plotly_chart(bar(comp, "hour_band", "orders",
                        title="Night vs daytime orders", y_title="Orders"), width="stretch")
        st.dataframe(comp.rename(columns={"hour_band": "Hour band", "orders": "Orders", "gmv": "GMV (₹)", "on_time": "On-time rate"}
                                 ).style.format({"GMV (₹)": "₹{:,.0f}", "On-time rate": "{:.1%}"}), width="stretch", hide_index=True)

elif page == "Unit economics":
    # Store-night fixed costs in the existing SQL analysis begin at launch.
    econ_orders = orders[orders.order_date.dt.date >=
                         pd.Timestamp("2026-09-28").date()].copy()
    if econ_orders.empty:
        st.info("No post-launch orders match the current filters.")
    else:
        fixed_stores = stores[stores.night_date.dt.date >=
                              pd.Timestamp("2026-09-28").date()]
        gross = econ_orders.gmv.sum()
        revenue = econ_orders.net_revenue.sum()
        rider = econ_orders.rider_cost_per_order.sum()
        packaging = econ_orders.packaging_cost_per_order.sum()
        fixed = fixed_stores.fixed_store_cost.sum(
        ) if not fixed_stores.empty and "Night" in band_sel else 0.
        before = econ_orders.contribution_before_store_cost.sum()
        after = before-fixed
        cpo = after/len(econ_orders)
        metrics([("GMV", money(gross)), ("Net revenue after discounts", money(
            revenue)), ("Rider costs", money(rider)), ("Packaging costs", money(packaging))])
        metrics([("Night store fixed costs", money(fixed)), ("Contribution before fixed costs", money(
            before)), ("Contribution after fixed costs", money(after)), ("Contribution per order", money(cpo, 2))])
        if "Night" in band_sel and after < 0:
            st.error(
                "Night operations are contribution-negative after night-store fixed costs in this filtered view.")
        elif "Night" in band_sel:
            st.success(
                "Night operations have positive contribution after night-store fixed costs in this filtered view.")
        else:
            st.info(
                "Include the Night hour band to assess night profitability; fixed costs apply to night-enabled stores.")
        st.caption("Fixed costs include eligible zero-order store-nights within the selected city/date range. The SQL model starts fixed costs at launch (28 Sep 2026).")
        a, b = st.columns(2)
        a.plotly_chart(waterfall(["Net revenue", "Rider cost", "Packaging", "Night fixed cost", "Contribution"], [
                       revenue, -rider, -packaging, -fixed, after], "Revenue-to-contribution bridge"), width="stretch")
        cost = pd.DataFrame({"Cost": ["Rider", "Packaging", "Night store fixed"], "Amount": [
                            rider, packaging, fixed]})
        fig = px.pie(cost, names="Cost", values="Amount", hole=.55, title="Cost breakdown",
                     color_discrete_sequence=["#172554", "#0f766e", "#f59e0b"])
        fig.update_layout(template="plotly_white")
        b.plotly_chart(fig, width="stretch")
        city = econ_orders.groupby("city", as_index=False).agg(
            before=("contribution_before_store_cost", "sum"), orders=("order_id", "count"))
        fc = fixed_stores.groupby("city").fixed_store_cost.sum(
        ) if "Night" in band_sel else pd.Series(dtype=float)
        city["contribution"] = city.before-city.city.map(fc).fillna(0)
        a, b = st.columns(2)
        a.plotly_chart(bar(city, "city", "contribution",
                       title="Contribution by city", y_title="₹ contribution"), width="stretch")
        hourly = econ_orders.groupby("hour_band", as_index=False).agg(
            contribution=("contribution_before_store_cost", "sum"))
        hourly["contribution"] -= hourly.hour_band.map(
            {"Night": fixed, "Day": 0}).fillna(0)
        b.plotly_chart(bar(hourly, "hour_band", "contribution",
                       title="Contribution by hour band", y_title="₹ contribution"), width="stretch")
        trend = econ_orders.groupby("week_start", as_index=False).agg(
            contribution=("contribution_before_store_cost", "sum"))
        st.plotly_chart(line(trend, "week_start", "contribution",
                        title="Weekly contribution before fixed costs", y_title="₹ contribution"), width="stretch")

else:
    activity = orders[orders.order_hour.between(0, 3) & (
        orders.order_date.dt.date >= pd.Timestamp("2026-09-28").date())].copy()
    ua = activity.groupby("customer_id", as_index=False).agg(night_orders=("order_id", "count"), gmv=(
        "gmv", "sum"), before=("contribution_before_store_cost", "sum"), after=("contribution_margin", "sum"))
    users = assignments.merge(ua, on="customer_id", how="left").fillna(
        {"night_orders": 0, "gmv": 0, "before": 0, "after": 0})
    if users.empty:
        st.info("No records match the current filters.")
    else:
        agg = users.groupby("experiment_group").agg(assigned=("customer_id", "nunique"), converted=("night_orders", lambda x: (
            x > 0).sum()), orders=("night_orders", "sum"), gmv=("gmv", "sum"), before=("before", "sum"), after=("after", "sum")).reset_index()
        agg["conversion"] = agg.converted/agg.assigned
        agg["orders_user"] = agg.orders/agg.assigned
        agg["aov"] = agg.gmv/agg.orders.replace(0, np.nan)
        agg["before_user"] = agg.before/agg.assigned
        agg["after_user"] = agg.after/agg.assigned
        show = agg.rename(columns={"experiment_group": "Group", "assigned": "Assigned users", "converted": "Converted users", "orders": "Night orders", "conversion": "Conversion rate",
                          "orders_user": "Orders/user", "aov": "AOV (₹)", "gmv": "GMV (₹)", "before_user": "Contribution/user before fixed (₹)", "after_user": "Contribution/user after fixed (₹)"})
        st.subheader("Assigned-user results")
        cols = ["Group", "Assigned users", "Converted users", "Conversion rate", "Night orders", "Orders/user",
                "AOV (₹)", "GMV (₹)", "Contribution/user before fixed (₹)", "Contribution/user after fixed (₹)"]
        st.dataframe(show[cols].style.format({"Conversion rate": "{:.2%}", "Orders/user": "{:.4f}", "AOV (₹)": "₹{:,.2f}", "GMV (₹)": "₹{:,.0f}",
                     "Contribution/user before fixed (₹)": "₹{:,.2f}", "Contribution/user after fixed (₹)": "₹{:,.2f}"}), width="stretch", hide_index=True)
        ctrl = users[users.experiment_group.str.lower().eq("control")]
        treat = users[users.experiment_group.str.lower().ne("control")]
        if len(ctrl) and len(treat):
            def welch(col):
                x = ctrl[col].astype(float).to_numpy()
                y = treat[col].astype(float).to_numpy()
                diff = y.mean()-x.mean()
                se = np.sqrt(x.var(ddof=1)/len(x)+y.var(ddof=1)/len(y))
                if se == 0:
                    return diff, diff, diff, (0. if diff else 1.)
                df = (x.var(ddof=1)/len(x)+y.var(ddof=1)/len(y))**2/((x.var(ddof=1) /
                                                                      len(x))**2/(len(x)-1)+(y.var(ddof=1)/len(y))**2/(len(y)-1))
                q = stats.t.ppf(.975, df)
                return diff, diff-q*se, diff+q*se, stats.ttest_ind(y, x, equal_var=False).pvalue
            delta, lo, hi, p = welch("night_orders")
            cd, cl, ch, cp = welch("before")
            cc = ctrl.night_orders.gt(0).sum()
            tc = treat.night_orders.gt(0).sum()
            if cc+tc == 0 or cc+tc == len(ctrl)+len(treat):
                pconv = np.nan
            else:
                pconv = stats.chi2_contingency(
                    [[cc, len(ctrl)-cc], [tc, len(treat)-tc]], correction=False)[1]
            p0 = cc/len(ctrl)
            p1 = tc/len(treat)
            dconv = p1-p0
            conv_se = np.sqrt(p0*(1-p0)/len(ctrl)+p1*(1-p1)/len(treat))
            conv_ci = (dconv-1.96*conv_se, dconv+1.96*conv_se)
            lift = delta/ctrl.night_orders.mean() if ctrl.night_orders.mean() else np.nan
            st.subheader("Effect, confidence intervals and significance")
            st.write(
                f"**Orders/user lift:** {lift:+.2%} • Welch p = {p:.3g} • 95% CI for change: [{lo:.4f}, {hi:.4f}] orders/user")
            pconv_text = f"{pconv:.3g}" if pd.notna(pconv) else "Unavailable"
            st.write(
                f"**Conversion difference:** {dconv:+.2%} • 95% CI: [{conv_ci[0]:+.2%}, {conv_ci[1]:+.2%}] • Chi-square p = {pconv_text}")
            st.write(
                f"**Contribution before fixed/user change:** ₹{cd:+,.2f} • Welch p = {cp:.3g} • 95% CI: [₹{cl:,.2f}, ₹{ch:,.2f}]")
            if p < .05 and cp < .05 and cd < 0:
                st.warning("Free delivery increases order frequency significantly, while significantly reducing contribution per assigned user before fixed costs. The existing analysis does not support a blanket rollout; test targeted incentives instead.")
            elif cp < .05 and cd < 0:
                st.warning(
                    "Free delivery reduces contribution per assigned user significantly in this filtered view. Prefer a targeted incentive test.")
            else:
                st.info("Filtered results do not establish a clear profitability effect. Review confidence intervals and the full assigned-user comparison.")
            a, b = st.columns(2)
            a.plotly_chart(bar(agg, "experiment_group", "orders_user",
                           title="Night orders per assigned user", y_title="Orders/user"), width="stretch")
            b.plotly_chart(bar(agg, "experiment_group", "conversion",
                           title="Conversion comparison", y_title="Conversion rate"), width="stretch")
            st.plotly_chart(bar(agg, "experiment_group", "before_user",
                            title="Contribution per assigned user before fixed costs", y_title="₹ / assigned user"), width="stretch")
            weekly = activity.drop(columns=["experiment_group"], errors="ignore").merge(assignments[["customer_id", "experiment_group"]],
                                                                                        on="customer_id", how="inner").groupby(["week_start", "experiment_group"], as_index=False).agg(orders=("order_id", "count"))
            den = assignments.groupby(
                "experiment_group").customer_id.nunique().rename("assigned")
            weekly = weekly.merge(den, on="experiment_group")
            weekly["orders_user"] = weekly.orders/weekly.assigned
            st.plotly_chart(line(weekly, "week_start", "orders_user", "experiment_group",
                            "Weekly orders per assigned user"), width="stretch")
            wide = weekly.pivot(
                index="week_start", columns="experiment_group", values="orders_user").reset_index()
            if "control" in wide and "free_delivery" in wide:
                wide["lift_pct"] = (wide.free_delivery/wide.control-1)*100
                st.plotly_chart(line(wide, "week_start", "lift_pct",
                                title="Weekly treatment lift", y_title="Lift (%)"), width="stretch")
        else:
            st.info(
                "Select both Control and free_delivery groups to calculate treatment effects.")

st.sidebar.divider()
st.sidebar.caption(
    "Source: existing DuckDB Gold/Silver analysis. Experiment metrics retain zero-order assigned users in the denominator.")
