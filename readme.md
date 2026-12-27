# Zippto Night Owl: Unit Economics & Experiment Analysis

An end-to-end analytics, unit economics, and A/B experimentation case study answering whether Zippto's midnight-to-4 AM delivery service (and its free-delivery experiment) is making or losing money.

* **Live Interactive Dashboard:** [Zippto Night Owl Streamlit App](https://zipptodataanalysis-ayghmnwtpmxgnvwnlvznxy.streamlit.app/)

* **Full Report:** [Report](https://docs.google.com/document/d/1qIM_Wad4yIiymff1jK6XltHG2Z9Sez-WSTULXYOSRVo/edit?usp=sharing)

* **GitHub Repository:** [github.com/lunaticScar/zippto_data_analysis](https://github.com/lunaticScar/zippto_data_analysis)

## Executive Summary & Decision

**Recommendation: Restructure Night Owl — end the free-delivery subsidy immediately, pause night operations in Hyderabad and Gurugram, and retain Bengaluru and Mumbai.**

* **Unit Economics:** Night orders (`00:00` to `04:00 IST`) lose **-₹21.52/order** vs. **+₹97.17/order** during the day once ₹58/order night rider costs and ₹2,300/store-night fixed costs (including zero-order store-nights) are allocated. Losses are concentrated in **Hyderabad (-₹52.14/order)** and **Gurugram (-₹50.65/order)**, while **Bengaluru (-₹1.77/order)** and **Mumbai (-₹9.41/order)** are near break-even.

* **A/B Experiment (Free Delivery vs. Control):** Randomization passed cleanly (SRM $p = 0.3389$; balanced pre-launch orders and AOV). Free delivery lifted night orders per assigned user by **+14.85%** ($p < 0.00001$) with no statistically significant impact on conversion (+1.67%, $p = 0.377$) or AOV (+₹0.99, $p = 0.707$), while worsening contribution margin per assigned user by **-₹19.20** (95% CI `[-₹20.51, -₹17.89]`, $p < 0.00001$).

* **Novelty Decay & Habit Check:** Weekly night order lift decayed from **+36.57% in Week 1** to **-0.03% in Week 8**. There is **no statistically significant daytime halo effect** (+0.95% daytime orders/user, $p = 0.275$).

## Key Results at a Glance

| Metric | Result | 
| ----- | ----- | 
| Raw order rows $\rightarrow$ Cleaned delivered orders (16 weeks) | `340,249` $\rightarrow$ **`316,981`** | 
| Raw UTC timestamps converted to IST (`legacy_pos`) | **`102,224`** | 
| Duplicate order rows removed | **`3,702`** | 
| Refund rows (`-R` suffix) linked to parent orders | **`10,005 / 10,005`** (100%) | 
| Night order share (since 28 Sep 2026) | **`16.89%`** | 
| Contribution margin / order (Night vs. Day) | **`-₹21.52`** vs. **`+₹97.17`** | 
| Most negative night margin city | **Hyderabad (`-₹52.14`/order)** | 
| Night repeat rate ($\ge 2$ night orders) | **`85.72%`** | 
| On-time delivery % (Night vs. Day) | **`80.31%`** vs. **`66.58%`** | 
| Refund rate (Night vs. Day) | **`2.72%`** vs. **`1.81%`** | 
| Experiment lift (night orders / assigned user) | **`+14.85%`** (`0.7467` vs. `0.6501`) | 
| 4-week night demand forecast (Holt-Winters) | **`13,432`** orders (vs. `14,280` prior 4 weeks) | 

## Methodology Highlights

1. **Data Quality & Cleaning (M1):** Converted all `102,224` `legacy_pos` UTC (`Z`) timestamps to IST before classifying `00:00`–`04:00 IST` and post-launch orders; deduplicated `3,702` order rows; stripped the `-R` suffix from `10,005` negative-GMV `REFUNDED` rows to link 100% of refunds to parent orders; removed `900` test orders; standardized 13 city spelling variants into 4 canonical cities.

2. **Unit Economics (M2):** Computed contribution margin as $0.22 \times (\text{GMV} - \text{Discount}) + \text{Delivery Fee} - \text{Rider Cost} - ₹7.00\text{ Packaging} - \text{Allocated Night Store Cost}$, using a full `night_enabled stores` $\times$ `launch_dates` calendar grid so zero-order store-nights (₹2,300/night) are fully accounted for.

3. **Experimentation & Bonus (M4 & Bonus):** Verified randomization via chi-square SRM and pre-launch covariate balance, evaluated treatment effects with Welch's t-test and two-proportion z-test, tracked 8-week novelty decay, tested for a daytime habit halo, built a 28-day Holt-Winters forecast, and embedded an **"Ask the Data"** read-only SQL explorer in Streamlit.

## Repository Structure

```
zippto_data_analysis/
├── app/
│   └── streamlit_app.py        # Interactive Streamlit + Plotly dashboard & "Ask the Data" SQL tab
├── data/
│   └── clean/                  # Cleaned DuckDB / Parquet tables powering SQL & dashboard
├── notebooks/
│   └── zippto_analysis.ipynb   # Full end-to-end Google Colab analysis (M1–M4 + Bonus)
├── report/
│   ├── charts/                 # Exported interactive Plotly charts (novelty decay, 4-week forecast)
│   ├── cfo_memo.md             # 1-page executive CFO memo (M6)
│   ├── ai_judgment_log.md      # AI verification & error-catching log (M7)
│   ├── m1_data_quality_audit.csv
│   └── m4_experiment_readout.csv
├── sql/
│   └── 03_twelve_questions.sql # Exact DuckDB SQL queries for all 12 business questions (M3)
├── requirements.txt            # Python dependencies for local & Streamlit Cloud deployment
└── README.md

```

## Tech Stack

* **Data & SQL Engine:** DuckDB, Pandas, PyArrow (Parquet)

* **Statistics & Forecasting:** SciPy (Chi-square SRM, Welch's t-test), Statsmodels (Two-proportion z-test, Holt-Winters Exponential Smoothing)

* **Visualization & App:** Streamlit, Plotly

## Run Locally

1. Clone the repository:

   ```
   git clone https://github.com/lunaticScar/zippto_data_analysis.git
   cd zippto_data_analysis
   
   ```

2. Install dependencies:

   ```
   pip install -r requirements.txt
   
   ```

3. Launch the Streamlit dashboard:

   ```
   streamlit run app/streamlit_app.py
   
   ```