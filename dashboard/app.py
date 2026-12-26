import ast
from pathlib import Path
import pandas as pd, plotly.express as px, streamlit as st

ROOT = Path(__file__).parent
st.set_page_config(page_title="Zippto Night Owl", layout="wide")
st.title("Zippto Night Owl: night operations")
data = st.cache_data(lambda: pd.read_parquet(ROOT / "data/orders_app.parquet"))()
table = lambda n: pd.read_csv(ROOT.parent / "outputs" / f"{n}.csv")

df = data
for col, label in [("city", "City"), ("hour_band", "Hour band"), ("week_start", "Week"), ("experiment_group", "Experiment group")]:
    pick = st.sidebar.multiselect(label, sorted(data[col].unique()))
    if pick:
        df = df[df[col].isin(pick)]
if df.empty:
    st.warning("No orders match these filters."); st.stop()

def summary(x, by):
    g = x.groupby(by)
    r = g.agg(orders=("gmv", "size"), gmv=("gmv", "sum"), aov=("gmv", "mean"), margin_per_order=("cm", "mean"), on_time_pct=("on_time", "mean"))
    r["on_time_pct"] *= 100
    r["repeat_pct"] = x.groupby([by, "cust"]).size().ge(2).groupby(level=0).mean() * 100
    return r.round(2).reset_index()

# question id -> (title, {column: (label, format)})
ANSWERS = {
    "q02": ("Net GMV by city since launch", {"city": ("City", "{}"), "net_gmv": ("Net GMV", "₹{:,.0f}")}),
    "q03": ("Night share of orders since launch", {"night_share_pct": ("Night share", "{:.2f}%")}),
    "q04": ("Average order value since launch", {"is_night": ("Period", "{}"), "aov": ("AOV", "₹{:,.2f}")}),
    "q05": ("On-time delivery since launch", {"is_night": ("Period", "{}"), "on_time_pct": ("On time", "{:.2f}%")}),
    "q06": ("Contribution margin per order since launch", {"is_night": ("Period", "{}"), "cm_per_order": ("Margin per order", "₹{:,.2f}")}),
    "q07": ("City with the weakest night margin", {"city": ("City", "{}"), "night_cm_per_order": ("Margin per night order", "₹{:,.2f}")}),
    "q08": ("Night repeat rate since launch", {"repeat_pct": ("Repeat rate", "{:.2f}%")}),
    "q09": ("Refund rate since launch", {"is_night": ("Period", "{}"), "refund_rate_pct": ("Refund rate", "{:.2f}%")}),
    "q10": ("Duplicate order rows removed", {"duplicates_removed": ("Rows", "{:,}")}),
    "q11": ("Raw rows stamped in UTC", {"utc_rows": ("Rows", "{:,}")}),
    "q12": ("Night orders per assigned user", {"free_delivery": ("Free delivery", "{:.3f}"), "control": ("Control", "{:.3f}"), "lift_pct": ("Lift", "{:+.2f}%")}),
}


def show_answer(q, row):
    title, cols = ANSWERS[q]
    records = ast.literal_eval(row["answer"])
    for r in records:
        if "is_night" in r:
            r["is_night"] = "Night" if r["is_night"] else "Day"
    st.markdown(f"**{title}**")
    if len(records) == 1:  # single result: show as metric cards
        for box, (key, (label, fmt)) in zip(st.columns(len(cols)), cols.items()):
            box.metric(label, fmt.format(records[0][key]))
    else:
        st.dataframe(pd.DataFrame([{label: fmt.format(r[key]) for key, (label, fmt) in cols.items()} for r in records]), hide_index=True)
    with st.expander("Show SQL"):
        st.code(row["query"], language="sql")


overview, experiment, forecast, ask = st.tabs(["Overview", "Experiment", "Forecast", "Ask the data"])
with overview:
    k = st.columns(6)
    repeat = df.groupby("cust").size().ge(2).mean() * 100
    for c, (name, val) in zip(k, [("Orders", f"{len(df):,}"), ("GMV (₹ cr)", f"{df.gmv.sum()/1e7:.2f}"), ("AOV (₹)", f"{df.gmv.mean():.0f}"),
            ("Margin/order (₹)", f"{df.cm.mean():.2f}"), ("Repeat %", f"{repeat:.1f}"), ("On-time %", f"{df.on_time.mean()*100:.1f}")]):
        c.metric(name, val)
    st.caption("Repeat % = customers with 2+ orders in the current selection. All 16 weeks unless a week is picked.")
    by = st.selectbox("Drill down by", ["city", "hour_band", "week_start", "experiment_group"])
    s = summary(df, by)
    st.plotly_chart(px.bar(s, x=by, y="margin_per_order", title="Contribution margin per order (₹)"))
    st.dataframe(s, hide_index=True)
    one = st.selectbox("Open one value by city", s[by])
    st.dataframe(summary(df[df[by] == one], "city"), hide_index=True)
with experiment:
    st.caption("Full experiment since launch; sidebar filters do not apply to these tests.")
    st.dataframe(table("experiment"), hide_index=True)
    st.plotly_chart(px.line(table("weekly_lift"), x="week_start", y="lift_pct", markers=True, title="Night order lift by week (%)"))
with forecast:
    f = table("forecast")
    st.plotly_chart(px.line(f, x="week_start", y="forecast", color="city", markers=True))
    st.dataframe(f, hide_index=True)
with ask:
    st.caption("Keyword matching over fixed, checked results. No generated SQL.")
    text = st.chat_input("Try: night margin, repeat rate, refund, on-time, lift, forecast")
    if text:
        st.chat_message("user").write(text)
        topics = {"margin": "q06", "city": "q07", "share": "q03", "gmv": "q02", "aov": "q04", "on-time": "q05",
                  "repeat": "q08", "refund": "q09", "lift": "q12", "duplicate": "q10", "utc": "q11"}
        a = table("answer_table")
        hit = [v for k, v in topics.items() if k in text.lower()]
        with st.chat_message("assistant"):
            if "forecast" in text.lower():
                st.dataframe(table("forecast"), hide_index=True)
            elif hit:
                # most specific topic wins: 'city' only when nothing else matches except margin
                q = "q07" if "city" in text.lower() and "margin" in text.lower() else hit[-1]
                row = a[a.question == q].iloc[0]
                show_answer(q, row)
            else:
                st.write("I can't answer that from the prepared metrics.")