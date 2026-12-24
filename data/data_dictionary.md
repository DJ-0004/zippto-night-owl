# Data dictionary

| File | Rows | Columns | Key |
|---|---|---|---|
| orders.csv | 340,249 raw | order_id, customer_id, store_id, rider_id, city, created_at, source_system, status, gmv, discount, delivery_fee, promo_code, promised_minutes, delivered_minutes, is_test | order_id (after dedup) |
| customers.csv | 42,000 | customer_id, city, signup_date | customer_id |
| stores.csv | 28 | store_id, city, night_enabled (16 are True) | store_id |
| riders.csv | 240 | rider_id, city | rider_id |
| experiment_assignment.csv | 42,000 (free_delivery 21,098; control 20,902) | customer_id, experiment_group, assigned_at (all 2026-09-28) | customer_id |
| cost_rider_by_hour.csv | 24 | hour, rider_cost_per_order | hour |
| cost_sheet.json | n/a | gross margin 0.22, packaging 7.0 per order, night store cost 2300 per store per night | n/a |

## Relationships
- orders to customers, stores, riders: many-to-one. The only unmatched customer is the test ID C_TEST_QA.
- customers to experiment_assignment: one-to-one.
- orders to cost_rider_by_hour: many-to-one on the IST hour.
- Refund rows: order_id = parent order_id + "-R".

## Columns added in orders_clean.parquet
created_ist, refund_amount, hour_ist, is_night, since_launch, week_start, on_time. City is standardised.

## Missing values
delivered_minutes is blank only on cancelled and refund rows. promo_code blank means no promo.
