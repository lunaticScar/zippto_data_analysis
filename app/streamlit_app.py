import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Zippto Night Owl Dashboard", layout="wide")
st.title("Zippto Night Owl — Unit Economics & Experiment Dashboard")

@st.cache_resource
def get_conn():
    return duckdb.connect("data/clean/zippto.duckdb", read_only=True)

con = get_conn()

@st.cache_data
def load_base_data():
    return con.sql("""
        SELECT
            o.*,
            COALESCE(e.experiment_group, 'unassigned') AS experiment_group,
            CASE
                WHEN o.order_hour_ist BETWEEN 0 AND 3 THEN 'Night (00-04)'
                WHEN o.order_hour_ist BETWEEN 4 AND 11 THEN 'Morning (04-12)'
                WHEN o.order_hour_ist BETWEEN 12 AND 17 THEN 'Afternoon (12-18)'
                ELSE 'Evening (18-24)'
            END AS hour_band,
            CAST(FLOOR(DATEDIFF('day', DATE '2026-09-28', o.order_date_ist) / 7) + 1 AS INT) AS launch_week
        FROM delivered_since_launch_econ o
        LEFT JOIN experiment_assignment e ON o.customer_id = e.customer_id
    """).df()

df_all = load_base_data()

# --- Sidebar Filters (City, Hour Band, Week, Experiment Group) ---
st.sidebar.header("Filters")
cities = sorted(df_all["city_clean"].dropna().unique())
sel_cities = st.sidebar.multiselect("City", cities, default=cities)

bands = ["Night (00-04)", "Morning (04-12)", "Afternoon (12-18)", "Evening (18-24)"]
sel_bands = st.sidebar.multiselect("Hour Band", bands, default=bands)

weeks = sorted(df_all["launch_week"].dropna().unique())
sel_weeks = st.sidebar.multiselect("Launch Week", weeks, default=weeks)

groups = sorted(df_all["experiment_group"].dropna().unique())
sel_groups = st.sidebar.multiselect("Experiment Group", groups, default=groups)

df = df_all[
    df_all["city_clean"].isin(sel_cities) &
    df_all["hour_band"].isin(sel_bands) &
    df_all["launch_week"].isin(sel_weeks) &
    df_all["experiment_group"].isin(sel_groups)
]

# --- Top KPI Row ---
cust_counts = df.groupby("customer_id")["order_id"].count()
repeat_rate = 100.0 * (cust_counts >= 2).mean() if len(cust_counts) > 0 else 0.0

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Orders", f"{len(df):,}")
c2.metric("Net GMV", f"₹{(df['gmv'] - df['refund_amt']).sum():,.0f}")
c3.metric("AOV (GMV)", f"₹{df['gmv'].mean():,.1f}" if len(df) else "₹0")
c4.metric("Margin / Order", f"₹{df['contribution_margin'].mean():,.1f}" if len(df) else "₹0")
c5.metric("Repeat Rate", f"{repeat_rate:.1f}%")
c6.metric("On-Time %", f"{100 * df['is_on_time'].mean():.1f}%" if len(df) else "0%")

tab1, tab2, tab3, tab4 = st.tabs([
    "Unit Economics & Drill-Down",
    "Experiment & Novelty Trend",
    "Store-Level Drill-Down",
    "Ask the Data (Bonus)"
])

with tab1:
    if len(df):
        pivot = df.pivot_table(
            index="city_clean", columns="order_hour_ist",
            values="contribution_margin", aggfunc="mean"
        )
        st.plotly_chart(
            px.imshow(pivot, text_auto=".1f", aspect="auto",
                      title="Contribution Margin per Order (City × Hour IST)",
                      color_continuous_scale="RdYlGn"),
            use_container_width=True
        )
        city_summary = df.groupby(["city_clean", "hour_band"], as_index=False).agg(
            orders=("order_id", "count"),
            net_gmv=("gmv", "sum"),
            avg_cm=("contribution_margin", "mean"),
            on_time_pct=("is_on_time", lambda x: 100 * x.mean())
        )
        st.dataframe(city_summary.round(2), use_container_width=True)

with tab2:
    if len(df):
        wk_exp = df.groupby(["launch_week", "experiment_group"], as_index=False).agg(
            orders=("order_id", "count"),
            avg_cm=("contribution_margin", "mean"),
            aov=("gmv", "mean")
        )
        st.plotly_chart(
            px.line(wk_exp, x="launch_week", y="orders", color="experiment_group",
                    markers=True, title="Weekly Orders by Experiment Group"),
            use_container_width=True
        )
        st.plotly_chart(
            px.line(wk_exp, x="launch_week", y="avg_cm", color="experiment_group",
                    markers=True, title="Weekly Contribution Margin / Order by Experiment Group"),
            use_container_width=True
        )

with tab3:
    if len(df):
        sel_city_drill = st.selectbox("Drill into City", sorted(df["city_clean"].unique()))
        store_df = (
            df[df["city_clean"] == sel_city_drill]
            .groupby("store_id", as_index=False)
            .agg(
                orders=("order_id", "count"),
                net_gmv=("gmv", "sum"),
                avg_cm=("contribution_margin", "mean"),
                on_time_pct=("is_on_time", lambda x: 100 * x.mean())
            )
            .sort_values("avg_cm")
        )
        st.dataframe(store_df.round(2), use_container_width=True)

with tab4:
    st.markdown("Query the cleaned DuckDB tables (`orders_clean`, `delivered_since_launch_econ`, `experiment_assignment`, `stores`) using read-only SQL.")
    preset = st.selectbox("Quick Preset Questions", [
        "SELECT city_clean, COUNT(*) AS orders, ROUND(AVG(contribution_margin), 2) AS avg_cm FROM delivered_since_launch_econ WHERE is_night GROUP BY 1 ORDER BY avg_cm;",
        "SELECT order_hour_ist, COUNT(*) AS orders, ROUND(AVG(contribution_margin), 2) AS avg_cm FROM delivered_since_launch_econ GROUP BY 1 ORDER BY 1;",
        "SELECT experiment_group, COUNT(*) AS users FROM experiment_assignment GROUP BY 1;"
    ])
    user_sql = st.text_area("SQL Query", value=preset, height=110)
    if st.button("Run Query"):
        if not user_sql.strip().lower().startswith(("select", "with")):
            st.error("Only read-only SELECT / WITH queries are allowed.")
        else:
            try:
                res = con.sql(user_sql).df()
                st.dataframe(res, use_container_width=True)
            except Exception as e:
                st.error(f"Query error: {e}")
