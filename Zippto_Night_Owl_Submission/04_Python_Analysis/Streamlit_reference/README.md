# Zippto Night Owl dashboard

## Run locally

From the workspace root, enter the dashboard folder and install the dependencies in a virtual environment.

```powershell
cd dashboard
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local address printed by Streamlit. On macOS or Linux, use `.venv/bin/python` in place of the Windows interpreter path. The bundled data is ready to use.

## Explore

Use the sidebar to switch among Executive Overview, Order and Revenue Analysis, Profitability Analysis, Customer Behaviour, Delivery Operations and Experiment Analysis. All pages share city, week, date, hour-band, period and experiment-group filters. Select multiple values to compare slices. The reset button restores the launch-period defaults.

The default date range covers 28 September through 22 November 2026. Week 9 begins at launch. The date picker also allows the earlier eight weeks. Historical cost-sheet calculations before launch are comparisons using the same rates. Experiment analysis includes only post-launch orders.

## Metric definitions

- Orders are cleaned delivered orders. Gross GMV is merchandise value before discounts and refunds. Net GMV adds signed refunds to gross GMV, attributed to the original order.
- AOV is gross GMV divided by delivered orders. On-time delivery means actual minutes do not exceed promised minutes.
- Night repeat rate is the share of customers with at least two night orders among customers with at least one night order in the selected slice.
- Revenue is 22% of GMV after discounts plus delivery fees. Contribution subtracts hourly rider cost, packaging and fixed night-store cost. Refund reversals are excluded from base revenue as in Stage 4.
- Overview and profitability views allocate fixed costs equally across each occupied store-night's orders. Zero-order store-night costs remain in the data and are allocated across the four night hours and city assignment shares for filtering. A group filter selects the share attached to its orders.
- The experiment view allocates the selected common fixed cost equally per assigned user, matching Stage 5 for the full launch cohort. All assigned users in selected cities remain in the denominator, including those with no orders. Group filters select which arms to display. A single selected arm cannot produce lift.
- Filtered experiment estimates are descriptive. Full-cohort confidence intervals and tests appear only when the full launch scope is selected. A selected date range may contain partial weeks.

The store file has an enabled flag and no opening or closing history. The calendar uses the Stage 4 assumption that enabled stores operate throughout the launch period.

## Folder structure

```text
dashboard/
  app.py                    Streamlit entry point and shared filters
  views.py                  Six page layouts
  charts.py                 Plotly charts
  metrics.py                Metric calculations and experiment denominators
  data_access.py            Bundle loading and filtering
  build_data.py             Rebuild and reconcile the bundle
  requirements.txt
  .streamlit/config.toml
  data/
    orders.parquet
    users.parquet
    overhead.parquet
    metadata.json
    experiment_results.csv
  tests/
    test_metrics.py
    test_app.py
```

The app reads only the bundled files. The bundle contains pseudonymous customer keys for repeat counting, city and group, and order-level financial data. It contains no original customer IDs. These records remain sensitive and should not be treated as anonymous.

## Rebuild the data

From the workspace root, after completing Stages 2–5, run

```powershell
python dashboard/build_data.py
```

The builder checks order counts against Stage 3, margin and net GMV against Stage 4, and group counts and contribution against Stage 5. It records source hashes in `data/metadata.json`. Restart the app after replacing the bundle so the cached data reloads.

## Test

From the dashboard folder, run

```powershell
python -m unittest discover -s tests -v
```

The tests cover KPI reconciliation, filters, zero-order overhead, experiment denominators and Streamlit page navigation. For a manual check, reset filters and compare the launch-period executive margin with ₹13,398,800.3296. In Experiment Analysis, compare night orders per assigned user with 0.746706 for free delivery and 0.650129 for control.

## Deploy on Streamlit Community Cloud

1. Confirm that the data owner permits hosting this bundle. Keep the repository and app access restricted as appropriate. Do not publish the raw Stage 1–5 datasets or secrets.
2. Put the **contents** of `dashboard/` at the root of a GitHub repository, including `data/`, `requirements.txt` and `.streamlit/config.toml`. Exclude the virtual environment and Python caches.
3. Connect GitHub to Community Cloud. Create an app and select the repository, branch and `app.py` entry point.
4. In advanced settings, select a Python version compatible with the pinned dependencies. The local build was tested with Python 3.13.
5. Deploy and verify the default KPI totals and the six pages. Review the app's sharing settings before inviting users.

If the repository root contains this entire workspace, select `dashboard/app.py` as the entry point and put the dependency file beside that entry point. The app resolves its data relative to its own files.

Official references

- [Deploy an app](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
- [File organization](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization)
- [App dependencies](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies)
