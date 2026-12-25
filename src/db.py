"""Shared DuckDB views. View `o`: cleaned delivered orders with contribution margin."""
import json
from pathlib import Path
import duckdb

def connect():
    c = json.loads(Path("data/raw/cost_sheet.json").read_text())
    con = duckdb.connect()
    for name, path in {"base": "data/processed/orders_clean.parquet", "stores": "data/raw/stores.csv",
                       "rider": "data/raw/cost_rider_by_hour.csv", "grp": "data/raw/experiment_assignment.csv",
                       "dq": "reports/data_quality_report.csv"}.items():
        con.execute(f"create view {name} as select * from '{path}'")
    # Night store cost: every night-enabled store, every night since launch (zero-order nights included),
    # pooled by city-week and spread over that city-week's night orders.
    con.execute(f"""create table o as
    with nights as (select distinct cast(created_ist as date) d, week_start from base where since_launch),
    fixed as (select s.city, n.week_start, count(*)*{c['night_store_cost_per_store_per_night_inr']} cost
              from nights n cross join stores s where s.night_enabled group by all),
    vol as (select city, week_start, count(*) n from base where is_night group by all)
    select b.*, g.experiment_group,
      {c['gross_margin_on_goods']}*(b.gmv-b.discount)+b.delivery_fee as net_revenue,
      r.rider_cost_per_order as rider_cost, {c['packaging_cost_per_order']} as packaging_cost,
      case when b.is_night then f.cost/v.n else 0 end as store_cost,
      net_revenue-rider_cost-packaging_cost-store_cost as cm,
      case when b.hour_ist<4 then '00-04 night' when b.hour_ist<12 then '04-12' when b.hour_ist<17 then '12-17'
           when b.hour_ist<22 then '17-22' else '22-24' end as hour_band
    from base b join rider r on r.hour=b.hour_ist join grp g using(customer_id)
    left join fixed f on f.city=b.city and f.week_start=b.week_start
    left join vol v on v.city=b.city and v.week_start=b.week_start""")
    return con
