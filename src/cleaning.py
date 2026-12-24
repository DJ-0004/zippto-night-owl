"""Zippto Night Owl cleaning pipeline. Reads data/raw, writes data/processed and reports.
Raw files are never modified. Run from the project root: python src/cleaning.py"""
from pathlib import Path
import pandas as pd

RAW, OUT, REPORTS = Path("data/raw"), Path("data/processed"), Path("reports")
LAUNCH = pd.Timestamp("2026-09-28 00:00:00")  # IST
CITY_MAP = {
    "bengaluru": "Bengaluru", "bangalore": "Bengaluru", "blr": "Bengaluru",
    "mumbai": "Mumbai", "bombay": "Mumbai",
    "gurugram": "Gurugram", "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad", "hyd": "Hyderabad",
}
log = []


def record(step, before, affected, after):
    log.append({"step": step, "rows_before": before, "rows_affected": affected, "rows_after": after})
    print(f"{step:<40} before={before:>7,} affected={affected:>7,} after={after:>7,}")


# Step 1: load
df = pd.read_csv(RAW / "orders.csv")
n = len(df)
record("1 load raw orders", n, 0, n)

# Step 2: city spellings (trim, lowercase, explicit map)
city = df["city"].str.strip().str.lower().map(CITY_MAP)
assert city.notna().all(), f"Unmapped city: {df.loc[city.isna(), 'city'].unique()}"
record("2 standardise city", n, int((city != df["city"]).sum()), n)
df["city"] = city

# Step 3: timestamps to IST (stored without timezone, all values mean IST)
is_utc = df["created_at"].str.endswith("Z")
assert (is_utc == df["source_system"].eq("legacy_pos")).all(), "UTC flag and source disagree"
ts = pd.to_datetime(df["created_at"].str.rstrip("Z").str.replace("T", " "), format="%Y-%m-%d %H:%M:%S")
df["created_ist"] = ts.where(~is_utc, ts + pd.Timedelta(hours=5, minutes=30))
record("3 convert UTC to IST", n, int(is_utc.sum()), n)

# Step 4: duplicates. Same order in every field once city and time are normalised.
key = [c for c in df.columns if c not in ("created_at", "source_system")]
before = len(df)
df = df.sort_values("source_system", kind="stable")  # keep the 'app' copy
df = df.drop_duplicates(subset=key, keep="first")
record("4 remove duplicate rows", before, before - len(df), len(df))
assert not df["order_id"].duplicated().any(), "Same order_id with conflicting values"

# Step 5: test orders
before = len(df)
test = df["is_test"]
assert (test == df["customer_id"].eq("C_TEST_QA")).all(), "Test markers disagree"
df = df[~test].copy()
record("5 remove test orders", before, before - len(df), len(df))
assert (df.loc[df["status"] != "REFUNDED", "discount"] <= df.loc[df["status"] != "REFUNDED", "gmv"]).all(), "Discount exceeds GMV"

# Step 6: refunds. Refund ids carry an '-R' suffix; strip it to find the parent order.
refunds = df[df["status"] == "REFUNDED"].copy()
assert refunds["order_id"].str.endswith("-R").all() and (refunds["gmv"] < 0).all()
refunds["parent_id"] = refunds["order_id"].str.removesuffix("-R")
per_order = (-refunds.groupby("parent_id")["gmv"].sum()).rename("refund_amount")
orders = df[df["status"] == "DELIVERED"].copy()
assert per_order.index.isin(orders["order_id"]).all(), "Refund without a delivered parent"
orders["refund_amount"] = orders["order_id"].map(per_order).fillna(0.0)
assert (orders["refund_amount"] <= orders["gmv"] + 0.01).all(), "Refund larger than order"
assert abs(orders["refund_amount"].sum() + refunds["gmv"].sum()) < 0.01
record("6a separate refund rows", len(df), len(refunds), len(df) - len(refunds))
cancelled = int((df["status"] == "CANCELLED").sum())
record("6b exclude cancelled orders", len(df) - len(refunds), cancelled, len(orders))

# Step 7: flags, always from the ORDER time (refund rows are stamped later)
orders["hour_ist"] = orders["created_ist"].dt.hour
orders["is_night"] = orders["hour_ist"] < 4
orders["since_launch"] = orders["created_ist"] >= LAUNCH
orders["week_start"] = orders["created_ist"].dt.normalize() - pd.to_timedelta(orders["created_ist"].dt.day_of_week, unit="D")
orders["on_time"] = orders["delivered_minutes"] <= orders["promised_minutes"]

# Step 8: validate against the dimension tables
stores = pd.read_csv(RAW / "stores.csv")
customers = pd.read_csv(RAW / "customers.csv")
riders = pd.read_csv(RAW / "riders.csv")
groups = pd.read_csv(RAW / "experiment_assignment.csv")
for table, col in ((stores, "store_id"), (customers, "customer_id"), (riders, "rider_id")):
    ref = orders[col].map(table.set_index(col)["city"])
    assert ref.notna().all() and (ref == orders["city"]).all(), f"{col}: orphan or city mismatch"
assert orders["customer_id"].isin(groups["customer_id"]).all()
assert groups["customer_id"].is_unique
assert orders["delivered_minutes"].notna().all()
night = orders[orders["is_night"]]
assert night["since_launch"].all(), "Night order before launch"
assert night["store_id"].map(stores.set_index("store_id")["night_enabled"]).all()

# Step 9: export
OUT.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(exist_ok=True)
orders.drop(columns=["is_test"]).to_parquet(OUT / "orders_clean.parquet", index=False)
refunds.to_parquet(OUT / "refunds_clean.parquet", index=False)
pd.DataFrame(log).to_csv(REPORTS / "data_quality_report.csv", index=False)
print("All checks passed.")
