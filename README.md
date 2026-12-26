# 🦉 Zippto Night Owl: Night Operations & Experiment Analysis

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![DuckDB](https://img.shields.io/badge/SQL-DuckDB-FFF000?logo=duckdb&logoColor=black)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Status](https://img.shields.io/badge/Status-Complete-2EA44F)

> **Business Question:** Zippto launched midnight–4 AM grocery delivery across 4 cities and waived the delivery fee for a random half of users. The CFO thinks nights burn cash. Growth says they build a habit. **This project settles it with data.**

---

## 🔗 Quick Links

- **Live Dashboard:** [Open Zippto Night Owl on Streamlit](https://zippto-night-owl-fczlzdx5xbwf2ekim6va2f.streamlit.app/) *(public, no login required)*
- **Executive Report (7 pages):** [`reports/REPORT.pdf`](reports/REPORT.pdf)
- **AI Usage & Verification Log:** [`AI_USAGE.md`](AI_USAGE.md)

---

## 📊 Executive Summary

**Decision:** Nights currently **lose money**. End the night free-delivery waiver and keep the night service only on a fix-or-close plan—restructuring **Gurugram** and **Hyderabad** first.

| Metric (Since Launch: 28 Sep 2026) | Day | Night (00:00–04:00) |
| :--- | :---: | :---: |
| **Contribution Margin / Order** | `+₹97.17` | **`−₹21.52`** |
| **Average Order Value (AOV)** | `₹575.30` | `₹475.08` |
| **On-Time Delivery Rate** | `66.58%` | `80.31%` |
| **Refund Rate (% of GMV)** | `1.81%` | `2.72%` |
| **Night Repeat Rate** | — | `85.72%` |

### Key Findings
- **Night Store Costs Drive the Loss:** Contribution margin per night order by city is **Bengaluru `−₹1.77`**, **Mumbai `−₹9.41`**, **Gurugram `−₹50.65`**, and **Hyderabad `−₹52.14`**.
- **Free Delivery Doesn't Pay Off:** The fee waiver lifted night orders per assigned user by **+14.85%** (`0.747` vs `0.650`), but weekly lift faded from **36.6% to ~0%** by week 8, and margin per assigned user fell **`₹7.47`** *(before night store cost)*.
- **Bonus 4-Week Forecast:** Directional demand estimates built from the 8 post-launch weeks (`outputs/forecast.csv`) highlight Bengaluru and Mumbai at nearly double the weekly volume of Gurugram and Hyderabad.

---

## 🧹 Data Quality & Traps Handled

Raw dataset (`340,249` rows across 16 weeks) cleaned down to **`316,981` delivered orders**:

1. **Timezone Standardisation:** Converted `102,224` UTC rows (`+05:30` to IST) *before* labelling night hours or applying the 28 September launch cutoff.
2. **Cross-System Deduplication:** Standardised 13 city spellings into 4 cities and fixed timestamps *before* deduplicating—catching all **`3,702` duplicate rows** (exact matching only finds `1,133`).
3. **Refund Linking (`-R` Suffix):** Separated `10,005` refund rows stamped 6 hours after their order, stripped the `-R` suffix, and joined amounts back to the original order.
4. **Night Store Costs:** Pooled by city-week to include store-nights with **zero orders**.

---

## 🗂️ Repository Structure

```text
zippto-night-owl/
├── dashboard/              # Streamlit app (Overview, Experiment, Forecast, Ask the data)
│   └── app.py
├── outputs/                # Derived CSVs (answer table, unit economics, experiment, forecast)
├── reports/                # Final Markdown & PDF deliverables (REPORT.pdf)
├── sql/                    # Checked SQL queries for the 12 business questions
├── src/                    # Python pipeline (profiling, cleaning, analysis, PDF builder)
├── AI_USAGE.md             # AI assistance log & personal verification checks
└── requirements.txt        # Python dependencies