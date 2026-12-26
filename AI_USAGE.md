# AI judgment
**Where AI helped:** data audit, cleaning code, SQL, statistics, dashboard, draft memo (Claude).
**How it was checked:** pipeline assertions (unique IDs, refunds within GMV, dimension matches).
**Where AI was wrong:** an early cleaning script checked discount against the largest GMV in the table, not each order's GMV, so the check could never catch a bad row. It was replaced with a row-by-row check and rerun.

## My own verification checks

| Check I ran | Method | My result | Matches? |
|---|---|---|---|
| Night contribution margin per order | Live Streamlit dashboard with **Hour band = 00-04 night**, compared with Q6 | -₹21.52 across 29,343 night orders (GMV ₹1.39 cr) | Yes |
| Night vs day AOV (Q4) | Night filter on the live dashboard (₹475), compared with the Q4 report table | Night ₹475.08 (day ₹575.30) | Yes |
| Night on-time % and repeat rate (Q5, Q8) | Dashboard KPI cards compared with `answer_table.csv` and the report | On-time 80.3%, repeat 85.7% | Yes |
| Worst city at night (Q7) | Unit economics table and dashboard city breakdown | Hyderabad -₹52.14 per order (-₹54.67 less refunds) | Yes |
| Ask the data: `night margin` | Asked in the chat tab and read the SQL under the toggle | Day +₹97.17, night -₹21.52 | Yes |

These checks confirm that the dashboard and report agree. Both use the same pipeline, so they do not independently test the cleaning or margin logic.