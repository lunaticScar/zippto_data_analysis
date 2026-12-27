# M7: AI Judgment Log

### Where AI Helped
- Accelerated boilerplate for DuckDB SQL queries, SciPy statistical tests (SRM chi-square, Welch's t-test, two-proportion z-test), and Streamlit/Plotly dashboard scaffolding.

### How Outputs Were Verified
- Reconciled raw row counts (340,249) step-by-step through every cleaning rule to final cleaned delivered orders (316,981).
- Cross-checked 100% of `REFUNDED` rows (10,005 / 10,005) after stripping the `-R` suffix from `order_id`.
- Verified that dashboard KPIs match the M3 SQL Answer Table exactly.

### One Specific Place AI Was Wrong (and How I Caught It)
- **Initial refund & timestamp assumptions:** The first draft of the cleaning script assumed `REFUNDED` rows shared identical `order_id`s with `DELIVERED` rows and parsed mixed naive/UTC strings in a single `pd.to_datetime()` call. Running a diagnostic check revealed the `-R` suffix on refund `order_id`s (`O0306630-R`) and a dtype conflict between `legacy_pos` (`Z` UTC) and `app` (IST) timestamps—fixing both prevented 0% refund matching and inaccurate midnight window classification.
