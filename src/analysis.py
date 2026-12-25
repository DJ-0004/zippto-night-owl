"""Answers the 12 questions and builds unit economics, experiment, cohort and forecast outputs."""
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
from db import connect

con = connect()
out = Path("outputs"); out.mkdir(exist_ok=True)
save = lambda df, name: (df.to_csv(out / f"{name}.csv", index=False), print(f"\n## {name}\n{df.to_string(index=False)}"))

# 12 questions
rows = []
for f in sorted(Path("sql").glob("q*.sql")):
    query = f.read_text().strip()
    rows.append({"question": f.stem, "answer": con.execute(query).df().to_dict("records"), "query": query})
save(pd.DataFrame(rows), "answer_table")

# Unit economics by city and hour band (since launch)
save(con.execute("""select city, hour_band, count(*) orders, round(avg(net_revenue),2) revenue,
  round(avg(rider_cost),2) rider, round(avg(packaging_cost),2) packaging, round(avg(store_cost),2) store,
  round(avg(cm),2) cm_per_order, round(avg(cm - 0.22*refund_amount),2) cm_if_refunds_deducted
  from o where since_launch group by all order by 1,2""").df(), "unit_economics")

# Experiment: one row per ASSIGNED user (intention to treat)
u = con.execute("""with a as (select customer_id, experiment_group g from grp),
  s as (select customer_id,
    count(*) filter (where not since_launch) pre_orders,
    count(*) filter (where since_launch) orders,
    count(*) filter (where since_launch and is_night) night_orders,
    count(*) filter (where since_launch and not is_night) day_orders,
    avg(gmv) filter (where since_launch and is_night) night_aov,
    sum(net_revenue-rider_cost-packaging_cost) filter (where since_launch) margin
    from o group by 1)
  select * from a left join s using(customer_id)""").df()
cols = ["pre_orders", "orders", "night_orders", "day_orders", "margin"]
u[cols] = u[cols].fillna(0)
u["converted"] = (u.night_orders > 0).astype(int)
res = []
for m in ["pre_orders", "converted", "night_orders", "orders", "day_orders", "night_aov", "margin"]:
    t, c = (u.loc[u.g == g, m].dropna() for g in ("free_delivery", "control"))
    diff = t.mean() - c.mean()
    se = np.sqrt(t.var() / len(t) + c.var() / len(c))
    res.append({"metric": m, "free_delivery": t.mean(), "control": c.mean(), "diff": diff,
                "ci_low": diff - 1.96 * se, "ci_high": diff + 1.96 * se,
                "p_value": stats.ttest_ind(t, c, equal_var=False).pvalue})
save(pd.DataFrame(res).round(5), "experiment")

# Randomisation: sample ratio and city balance
n = u.g.value_counts()
city = pd.read_csv("data/raw/customers.csv").merge(u[["customer_id", "g"]], on="customer_id")
save(pd.DataFrame({"check": ["sample_ratio_p", "city_balance_p"],
     "value": [stats.chisquare(n).pvalue, stats.chi2_contingency(pd.crosstab(city.city, city.g))[1]]}), "randomisation")

# Novelty: weekly night orders per assigned user
w = con.execute("select week_start, experiment_group g, count(*) n from o where is_night group by all").df()
w = w.pivot(index="week_start", columns="g", values="n") / n
w["lift_pct"] = 100 * (w.free_delivery / w.control - 1)
save(w.reset_index().round({"control":4,"free_delivery":4,"lift_pct":2}), "weekly_lift")

# Bonus 1: did night users already order more during the day?
d = con.execute("""with ids as (select distinct customer_id from o where is_night),
  x as (select c.customer_id, (c.customer_id in (select * from ids)) night_user,
    count(o.order_id) filter (where not o.since_launch) pre_day,
    count(o.order_id) filter (where o.since_launch and not o.is_night) post_day
    from grp c left join o using(customer_id) group by 1)
  select night_user, count(*) users, avg(pre_day) pre_day_orders, avg(post_day) post_day_orders,
  avg(post_day-pre_day) change from x group by 1 order by 1""").df()
save(d.round(3), "night_user_cohort")

# Bonus 2: 4-week forecast per city, model chosen by 2-week backtest
s = con.execute("select city, week_start, count(*) n from o where is_night group by all order by all").df()
models = {"naive": lambda y, h: np.repeat(y[-1], h),
          "mean_3": lambda y, h: np.repeat(y[-3:].mean(), h),
          "damped_trend": lambda y, h: y[-1] + np.polyfit(range(4), y[-4:], 1)[0] * np.cumsum(0.7 ** np.arange(1, h + 1))}
fc = []
for c, g in s.groupby("city"):
    y = g.n.to_numpy(float)
    err = {k: np.sqrt(np.mean((f(y[:-2], 2) - y[-2:]) ** 2)) for k, f in models.items()}
    best = min(err, key=err.get)
    for i, v in enumerate(models[best](y, 4), 1):
        fc.append({"city": c, "week_start": g.week_start.max() + pd.Timedelta(weeks=i), "forecast": v,
                   "low": max(0, v - 1.96 * err[best]), "high": v + 1.96 * err[best], "model": best, "rmse": err[best]})
save(pd.DataFrame(fc).round({"forecast":1,"low":1,"high":1,"rmse":1}), "forecast")

# Slim file for the deployed dashboard (customer ids replaced by numbers)
a = con.execute("""select dense_rank() over (order by customer_id) cust, city, hour_band, week_start, experiment_group,
  is_night, since_launch, on_time, gmv, refund_amount, net_revenue, rider_cost, packaging_cost, store_cost, cm from o""").df()
Path("dashboard/data").mkdir(parents=True, exist_ok=True)
a.to_parquet("dashboard/data/orders_app.parquet", index=False)
