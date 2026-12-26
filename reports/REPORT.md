# Zippto Night Owl: are late-night orders making money?

<div class="callout" markdown="1">

**Answer: not yet.** Night contribution margin is -₹21.52 per order against +₹97.17 by day. Free delivery raised night orders but lowered margin per assigned user.

**Live dashboard:** [https://zippto-night-owl-fczlzdx5xbwf2ekim6va2f.streamlit.app/](https://zippto-night-owl-fczlzdx5xbwf2ekim6va2f.streamlit.app/)

</div>

<div class="memo" markdown="1">

## CFO memo: night delivery

| | |
|---|---|
| **To** | Chief Financial Officer, Zippto |
| **From** | Dev |
| **Date** | 26 December 2026 |
| **Subject** | Are midnight-to-4 AM orders making or losing money? |

<div class="callout" markdown="1">

**Decision: fix before keeping.** Nights lose money today. End night free delivery now, and keep night service only on a fix-or-close plan, starting with Gurugram and Hyderabad.

</div>

### Evidence (since 28 September 2026)

| Measure | Night | Day |
|---|---|---|
| Contribution margin per order | **-₹21.52** | +₹97.17 |

| City | Bengaluru | Mumbai | Gurugram | Hyderabad |
|---|---|---|---|---|
| Night margin per order | -₹1.77 | -₹9.41 | -₹50.65 | -₹52.14 |

1. **Fixed store cost drives the loss.** It is ₹51 to ₹102 per night order, depending on the city.
2. **All four cities lose money at night.** Gurugram and Hyderabad are by far the worst.
3. **Free delivery does not pay back.** Night orders per assigned user rose 14.9%, but margin per assigned user (before night store cost) fell ₹7.47 (95% CI ₹1.16 to ₹13.77). Weekly lift faded from 36.6% to about 0%.

### Risks

- Closing night stores may lose orders instead of moving them to other stores.
- Eight weeks is short. An 85.7% night repeat rate does not prove that nights create extra demand.
- Contribution margin is not profit. It follows the cost sheet and does not deduct refunds.

### Next 4 weeks

1. Remove the night delivery-fee waiver.
2. Pilot fewer night stores in one loss-making city, tracking orders, on-time % and margin.
3. Continue night service in that city only if night margin per order turns positive.

</div>

<div class="pagebreak"></div>

## Data quality

| Issue | Rows affected | Fix | Rows before | Rows after |
|---|---|---|---|---|
| City spellings | 102,359 | Map to 4 city names | 340,249 | 340,249 |
| UTC mixed with IST | 102,224 | Add 5:30 to UTC rows | 340,249 | 340,249 |
| Duplicate rows | 3,702 | Match on all fields after city and time fixes | 340,249 | 336,547 |
| Test orders | 900 | Remove test-flagged rows | 336,547 | 335,647 |
| Refunds as negative rows | 10,005 | Strip -R, attach amount to parent | 335,647 | 325,642 |
| Cancelled orders | 8,661 | Exclude (delivered only) | 325,642 | 316,981 |


Duplicates are removed before test orders; 17 of the 3,702 were test rows.

## The 12 business questions

Night is 00:00 to 04:00 IST. Since launch is from 28 September 2026. Queries are in the appendix.

| # | Question | Answer |
|---|---|---|
| Q1 | Delivered orders after cleaning (16 weeks) | 316,981 |
| Q2 | Net GMV by city since launch, ranked | 1. Bengaluru ₹32,123,772; 2. Mumbai ₹29,164,027; 3. Gurugram ₹17,017,373; 4. Hyderabad ₹16,815,853 |
| Q3 | Night share of orders | 16.89% |
| Q4 | Average order value | Night ₹475.08; Day ₹575.30 |
| Q5 | On-time % | Night 80.31%; Day 66.58% |
| Q6 | Contribution margin per order | Night ₹-21.52; Day ₹97.17 |
| Q7 | Most negative night margin | Hyderabad (₹-52.14) |
| Q8 | Night repeat rate | 85.72% |
| Q9 | Refund rate | Night 2.719%; Day 1.810% |
| Q10 | Duplicate order rows removed | 3,702 |
| Q11 | Raw rows stamped in UTC | 102,224 |
| Q12 | Night orders per assigned user | Free delivery 0.747; control 0.650; lift +14.85% |


## Unit economics

Margin = 22% of (GMV - discount) + delivery fee - rider - packaging - night store cost. Store cost covers every night-enabled store on every night, pooled by city and week. All amounts are ₹ per order.

| City | Hours (IST) | Orders | Net revenue | Rider | Pack | Store | Margin | Margin less refunds |
|---|---|---|---|---|---|---|---|---|
| Bengaluru | 00-04 | 10,070 | 114.39 | 58.00 | 7.00 | 51.16 | -1.77 | -4.69 |
| Bengaluru | 04-12 | 10,267 | 138.70 | 34.00 | 7.00 | 0.00 | 97.70 | 95.35 |
| Bengaluru | 12-17 | 13,182 | 140.50 | 34.00 | 7.00 | 0.00 | 99.50 | 97.23 |
| Bengaluru | 17-22 | 20,273 | 137.97 | 34.00 | 7.00 | 0.00 | 96.97 | 94.67 |
| Bengaluru | 22-24 | 4,957 | 137.85 | 42.00 | 7.00 | 0.00 | 88.85 | 86.48 |
| Gurugram | 00-04 | 5,239 | 112.68 | 58.00 | 7.00 | 98.34 | -50.65 | -53.49 |
| Gurugram | 04-12 | 5,413 | 139.12 | 34.00 | 7.00 | 0.00 | 98.12 | 95.64 |
| Gurugram | 12-17 | 7,121 | 140.33 | 34.00 | 7.00 | 0.00 | 99.33 | 96.98 |
| Gurugram | 17-22 | 10,625 | 139.04 | 34.00 | 7.00 | 0.00 | 98.04 | 95.85 |
| Gurugram | 22-24 | 2,611 | 139.26 | 42.00 | 7.00 | 0.00 | 90.26 | 88.24 |
| Hyderabad | 00-04 | 5,061 | 114.65 | 58.00 | 7.00 | 101.80 | -52.14 | -54.67 |
| Hyderabad | 04-12 | 5,523 | 137.94 | 34.00 | 7.00 | 0.00 | 96.94 | 94.46 |
| Hyderabad | 12-17 | 7,035 | 139.11 | 34.00 | 7.00 | 0.00 | 98.11 | 95.99 |
| Hyderabad | 17-22 | 10,467 | 138.99 | 34.00 | 7.00 | 0.00 | 97.99 | 95.82 |
| Hyderabad | 22-24 | 2,556 | 140.37 | 42.00 | 7.00 | 0.00 | 91.37 | 89.17 |
| Mumbai | 00-04 | 8,973 | 113.01 | 58.00 | 7.00 | 57.42 | -9.41 | -12.34 |
| Mumbai | 04-12 | 9,342 | 138.62 | 34.00 | 7.00 | 0.00 | 97.62 | 95.36 |
| Mumbai | 12-17 | 12,097 | 139.39 | 34.00 | 7.00 | 0.00 | 98.39 | 95.97 |
| Mumbai | 17-22 | 18,382 | 138.74 | 34.00 | 7.00 | 0.00 | 97.74 | 95.52 |
| Mumbai | 22-24 | 4,532 | 139.41 | 42.00 | 7.00 | 0.00 | 90.41 | 87.84 |


## Experiment: free delivery vs control

Intention to treat, per assigned user. Welch t-test and 95% normal intervals. Several metrics were tested with no multiple-comparison correction.

Randomisation checks: sample ratio p = 0.339, city balance p = 0.492. Pre-launch orders also show no significant difference.

| Metric per user | Free delivery | Control | Difference | 95% CI | p-value |
|---|---|---|---|---|---|
| Orders before launch | 3.41 | 3.41 | -0.0066 | -0.0648 to 0.0517 | 0.826 |
| Night conversion (share) | 0.2153 | 0.2117 | 0.0035 | -0.0043 to 0.0114 | 0.377 |
| Night orders | 0.7467 | 0.6501 | 0.0966 | 0.0670 to 0.1262 | <0.001 |
| All orders | 4.20 | 4.07 | 0.1292 | 0.0635 to 0.1949 | <0.001 |
| Day orders | 3.45 | 3.42 | 0.0326 | -0.0260 to 0.0912 | 0.275 |
| Night AOV (₹, buyers only) | 473.89 | 474.34 | -0.4450 | -6.45 to 5.56 | 0.884 |
| Margin (₹, before store cost) | 364.37 | 371.84 | -7.47 | -13.77 to -1.16 | 0.020 |


### Novelty check: weekly night orders per assigned user

| Week starting | Free delivery | Control | Lift |
|---|---|---|---|
| 2026-09-28 | 0.1084 | 0.0794 | +36.6% |
| 2026-10-05 | 0.1003 | 0.0789 | +27.2% |
| 2026-10-12 | 0.0954 | 0.0851 | +12.1% |
| 2026-10-19 | 0.0904 | 0.0790 | +14.4% |
| 2026-10-26 | 0.0883 | 0.0801 | +10.2% |
| 2026-11-02 | 0.0917 | 0.0815 | +12.5% |
| 2026-11-09 | 0.0880 | 0.0819 | +7.5% |
| 2026-11-16 | 0.0842 | 0.0843 | -0.0% |


## Bonus: do night users order more in the day?

| Group | Users | Day orders before launch | Day orders since launch | Change |
|---|---|---|---|---|
| Other users | 33,032 | 3.399 | 3.437 | +0.038 |
| Night users | 8,968 | 3.454 | 3.439 | -0.015 |


Night users' day orders did not rise relative to others. The groups are self-selected, so this is not causal.

## Bonus: 4-week night demand forecast

| Week starting | Bengaluru | Gurugram | Hyderabad | Mumbai |
|---|---|---|---|---|
| 2026-11-23 | 1,223 (1,163 to 1,283) | 617 (580 to 653) | 612 (567 to 658) | 1,119 (1,082 to 1,155) |
| 2026-11-30 | 1,223 (1,163 to 1,283) | 615 (579 to 652) | 612 (567 to 658) | 1,119 (1,082 to 1,155) |
| 2026-12-07 | 1,223 (1,163 to 1,283) | 614 (578 to 651) | 612 (567 to 658) | 1,119 (1,082 to 1,155) |
| 2026-12-14 | 1,223 (1,163 to 1,283) | 614 (577 to 650) | 612 (567 to 658) | 1,119 (1,082 to 1,155) |


| City | Model | Backtest RMSE (orders) |
|---|---|---|
| Bengaluru | naive | 30.7 |
| Gurugram | damped trend | 18.7 |
| Hyderabad | mean 3 | 23.0 |
| Mumbai | mean 3 | 18.6 |


Only 8 weekly points exist and a 2-week backtest picked each model, so the ranges are rough and likely too narrow.

## Limitations and recommendation

End the night fee waiver and pilot fewer night stores before deciding to close nights. Eight weeks is short, order transfer between stores is untested, and the cost sheet omits some costs such as marketing.

## AI judgment

**Where AI helped:** data audit, cleaning code, SQL, statistics, dashboard, draft memo (Claude).

**How it was checked:** pipeline assertions for unique order IDs, refunds within GMV and matching dimension tables.

**Where AI was wrong:** an early cleaning script compared each discount with the largest GMV in the table, not that order's GMV, so the check could not catch a bad row. It was replaced with a row-by-row check and rerun.

### My own verification checks


| Check I ran | Method | My result | Matches? |
|---|---|---|---|
| Night contribution margin per order | Live Streamlit dashboard with **Hour band = 00-04 night**, compared with Q6 | -₹21.52 across 29,343 night orders (GMV ₹1.39 cr) | Yes |
| Night vs day AOV (Q4) | Night filter on the live dashboard (₹475), compared with the Q4 report table | Night ₹475.08 (day ₹575.30) | Yes |
| Night on-time % and repeat rate (Q5, Q8) | Dashboard KPI cards compared with `answer_table.csv` and the report | On-time 80.3%, repeat 85.7% | Yes |
| Worst city at night (Q7) | Unit economics table and dashboard city breakdown | Hyderabad -₹52.14 per order (-₹54.67 less refunds) | Yes |
| Ask the data: `night margin` | Asked in the chat tab and read the SQL under the toggle | Day +₹97.17, night -₹21.52 | Yes |

These checks confirm that the dashboard and report agree. Both use the same pipeline, so they do not independently test the cleaning or margin logic.


<div class="pagebreak"></div>

## Appendix: SQL

**Q1**

```sql
select count(*) delivered_orders from o
```

**Q2**

```sql
select city, round(sum(gmv-refund_amount),2) net_gmv from o where since_launch group by city order by 2 desc
```

**Q3**

```sql
select round(100*avg(is_night::int),2) night_share_pct from o where since_launch
```

**Q4**

```sql
select is_night, round(avg(gmv),2) aov from o where since_launch group by 1 order by 1
```

**Q5**

```sql
select is_night, round(100*avg(on_time::int),2) on_time_pct from o where since_launch group by 1 order by 1
```

**Q6**

```sql
select is_night, round(avg(cm),2) cm_per_order from o where since_launch group by 1 order by 1
```

**Q7**

```sql
select city, round(avg(cm),2) night_cm_per_order from o where since_launch and is_night group by 1 order by 2 limit 1
```

**Q8**

```sql
with u as (select customer_id, count(*) n from o where since_launch and is_night group by 1) select round(100*avg((n>=2)::int),2) repeat_pct from u
```

**Q9**

```sql
select is_night, round(100*sum(refund_amount)/sum(gmv),3) refund_rate_pct from o where since_launch group by 1 order by 1
```

**Q10**

```sql
select rows_affected duplicates_removed from dq where step like '4 %'
```

**Q11**

```sql
select rows_affected utc_rows from dq where step like '3 %'
```

**Q12**

```sql
with a as (select experiment_group g, count(*) users from grp group by 1), n as (select experiment_group g, count(*) orders from o where since_launch and is_night group by 1), r as (select g, orders*1.0/users rate from a join n using(g)) select t.rate free_delivery, c.rate control, 100*(t.rate/c.rate-1) lift_pct from r t, r c where t.g='free_delivery' and c.g='control'
```