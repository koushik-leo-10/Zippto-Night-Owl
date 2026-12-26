# Zippto Night Owl — AkkioJob India AI Open Hackathon

> **Live Demo URL:** `https://YOUR-DEPLOYED-APP-URL` *(replace after deploying via Streamlit Community Cloud, Render, or Docker below)*

An end-to-end generative & decision data analysis project evaluating whether Zippto's midnight delivery service (00:00–03:59 IST) covers the incremental store and rider costs, and whether broad free-delivery incentives create profitable demand.

---

## Problem Statement

Quick-commerce platforms face steep late-night unit economics: fewer orders share fixed dark-store operating costs while hourly rider payouts rise overnight. Zippto launched its **Night Owl** window on **28 September 2026** alongside a randomized user-level free-delivery experiment (`42,000` assigned users). Leadership needed a rigorous, auditable answer to:

1. Are late-night orders profitable after variable rider/packaging costs, refunds, and fixed store-night costs?
2. How do demand, AOV, customer repeat behavior, and delivery SLAs differ between Night (`00:00–03:59 IST`) and Day (`04:00–23:59 IST`)?
3. Did free delivery drive incremental night orders and positive contribution margin, or subsidize unprofitable volume?

---

## Solution Overview & Key Findings

This repository delivers a reproducible analytics pipeline (Python + SQLite), a self-contained **interactive Streamlit + Plotly web dashboard**, a **parameterized Power BI PBIP/PBIR project** (23 tables, 125 DAX measures, 14 pages), executive memos (PDF), design specs, and full QA evidence.

| Metric (Launch Window: 28 Sep – 22 Nov 2026) | Verified Value |
| --- | --- |
| Cleaned delivered orders (all weeks / launch) | `316,981` / `173,726` |
| Night order share (`00:00–03:59 IST`) | `16.89%` (`29,343` orders) |
| Gross GMV / Refunded GMV / Net GMV | `₹97,003,805.44` / `₹1,882,781.03` / `₹95,121,024.41` |
| Total launch contribution margin | `₹13,398,800.33` |
| Fixed night-store cost (`896` store-nights, `16` stores) | `₹2,060,800.00` |
| Night contribution margin (total / per order) | `−₹631,513.43` (`−₹21.52` vs `₹97.17` day) |
| Night repeat rate | `85.72%` |
| Experiment lift (night orders / assigned user) | `+14.85%` (`0.746706` vs `0.650129`) |
| Exploratory night contribution / assigned user | `−₹12.48` (free delivery vs control) |

**Recommendation:** Continue Night Owl operations with a **targeted utilization pilot** (starting in Bengaluru, then Mumbai) and **pause broad free delivery**, reviewing Hyderabad and Gurugram coverage and rider costs before expanding.

---

## Architecture Summary

```mermaid
flowchart LR
    A["Stage 1: Raw CSV/JSON\n(orders, customers, stores, riders,\ncost sheet, experiment)"] --> B["Stage 2: Cleaning & Audit\n(dedup, IST normalization,\noriginal-order refund linking)"]
    B --> C["Stage 3–5: SQLite & Python\n(integer-paise SQL, unit economics,\nITT bootstrap & Holm tests)"]
    C --> D["dashboard/build_data.py\n(reconciled Parquet bundle,\n~6.2 MB)"]
    D --> E["Live Web App\nStreamlit + Plotly\n(6 interactive pages)"]
    C --> F["Power BI PBIP / PBIR\n(23 tables, 125 DAX measures,\n14 pages, parameterized pRoot)"]
    C --> G["Executive Memo & QA\n(PDF reports, specs, evidence)"]
```

---

## Tech Stack

- **Data Engineering & Statistics:** Python `3.13`, pandas `2.3.3`, NumPy `2.5.3`, PyArrow `23.0.1`, SQLite (integer-paise precision)
- **Web Dashboard (Deployable Live):** Streamlit `1.55.0`, Plotly `7.1.0`, Parquet bundle (`dashboard/data/`)
- **BI & Semantic Model:** Power BI Project (`.pbip` / PBIR v2.4.0), Tabular Model (`model.bim`, compat `1600`), Power Query M, DAX (`125` measures)
- **Container & Cloud Deployment:** Docker (`python:3.13-slim`, non-root user, healthcheck), `render.yaml` (Render Blueprint), Streamlit Community Cloud ready

---

## Repository Structure

```text
.
├── dashboard/                      # Self-contained live Streamlit app + bundled Parquet data
│   ├── app.py                      # Entry point, shared filters, optional POWER_BI_REPORT_URL link
│   ├── data_access.py              # Bundle loader (supports ZIPPTO_DATA_DIR override)
│   ├── metrics.py                  # Shared KPI, overhead, and ITT experiment calculations
│   ├── views.py                    # 6 interactive dashboard pages + CSV exports
│   ├── charts.py                   # Plotly figure helpers
│   ├── build_data.py               # Rebuilds & reconciles dashboard/data/ from Stages 2–5
│   ├── requirements.txt            # Pinned runtime dependencies
│   ├── .streamlit/config.toml      # Theme & production server defaults
│   ├── data/                       # Validated Parquet bundle (~6.2 MB)
│   └── tests/                      # Unit + Streamlit AppTest smoke suite
├── stage1/ – stage5/               # Raw data, cleaning, SQLite queries, unit economics & stats
├── stage8b/ – stage8h/             # Power Query M, DAX library, PBIP/PBIR builds, Figma specs & QA
├── Zippto_Night_Owl_Submission/    # Final packaged submission deliverables
│   ├── 05_PowerBI/                 # Fixed, parameterized PBIP/PBIR project + relink_powerbi.py
│   ├── 06_Figma_Design/            # Design tokens, specs, schematic SVGs
│   ├── 07_Canva_Presentation/      # 16-slide outline & content
│   ├── 08_Executive_Memo/          # CFO memo & final report PDFs
│   └── 09_Validation_and_QA/       # Reconciliation & QA evidence
├── Dockerfile                      # Production container for the Streamlit app
├── .dockerignore                   # Keeps build context minimal (~6.3 MB)
├── render.yaml                     # Render Web Service deployment blueprint
├── .env.example                    # Documented optional environment variables
└── .gitignore                      # Excludes secrets, .env, caches, temp & binary files
```

---

## Quick Start (Local Development)

### 1. Run the Interactive Streamlit Dashboard

```powershell
cd dashboard
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On macOS/Linux, substitute `.venv/bin/python`. Optional environment variables are documented in [`.env.example`](.env.example).

### 2. Run Automated Tests

```powershell
cd dashboard
python -m unittest discover -s tests -v
```

### 3. Rebuild the Dashboard Data Bundle *(optional, after editing Stages 2–5)*

```powershell
python dashboard/build_data.py
```

---

## Deploy Live

### Option A — Streamlit Community Cloud (Fastest, Free)
1. Push the repository to GitHub (confirming data-sharing permissions for `dashboard/data/`).
2. Go to [share.streamlit.io](https://share.streamlit.io) → **New app**.
3. Set **Main file path** to `dashboard/app.py` and select Python `3.13`.
4. *(Optional)* Add `POWER_BI_REPORT_URL = "https://app.powerbi.com/view?r=..."` in **Settings → Secrets** to surface a sidebar link to your published Power BI report.
5. Click **Deploy** and verify all 6 pages load and `Executive Overview` shows `₹13,398,800.33` total launch margin.

### Option B — Render (`render.yaml`)
1. Push this repo to GitHub.
2. In Render Dashboard → **New → Blueprint**, select the repository.
3. Render automatically reads [`render.yaml`](render.yaml), builds [`Dockerfile`](Dockerfile), and polls `/_stcore/health`.
4. *(Optional)* Configure `POWER_BI_REPORT_URL` in Render's Environment tab (marked `sync: false`).

### Option C — Docker (Any Cloud / VPS)
```bash
docker build -t zippto-night-owl .
docker run -p 8501:8501 -e PORT=8501 zippto-night-owl
# Health check: curl http://127.0.0.1:8501/_stcore/health
```

---

## Power BI Dashboard & Preview Notes

The PBIP/PBIR project lives in [`Zippto_Night_Owl_Submission/05_PowerBI/project/Zippto Night Owl.pbip`](Zippto_Night_Owl_Submission/05_PowerBI/project/Zippto%20Night%20Owl.pbip) (mirrored in `stage8f/project/`).

**Fixes applied during final audit:**
- **Parameterized data source (`pRoot` + `fnLoadBinary`):** Removed all 19 inline hardcoded `E:/India AI Open` references from `model.bim`. `pRoot` is now a single Power Query parameter (`model.expressions`), and `fnLoadBinary` supports **both** HTTPS cloud storage (`Web.Contents` with `RelativePath`, refreshable in Power BI Service without dynamic-source errors) and local/gateway paths (`File.Contents`).
- **UTF-8 BOM fix in `fnCsv`:** Added `Table.TransformColumnNames(..., each Text.TrimStart(_, Character.FromNumber(65279)))` so `stage3/final_metrics.csv` loads cleanly without modifying its hashed source file.
- **Escaped `T` literal in `fnIst`:** Updated `DateTime.FromText` format to `"yyyy-MM-dd'T'HH:mm:ss"`.
- **Date-table metadata:** Marked `DimDate` as `dataCategory: "Time"` with `DimDate[Date]` as key (`isKey: true`, `formatString: "yyyy-mm-dd"`).
- **PBIR visual flags:** Added `"active": true` to 42 projections and `"drillFilterOtherVisuals": true` to 30 Stage 8E visuals (2 *Executive Overview* Night − Day cards, 2 drillthrough pages, 6 tooltip pages).

**To open and refresh Power BI Desktop locally:**
```powershell
python Zippto_Night_Owl_Submission/05_PowerBI/relink_powerbi.py "E:/India AI Open"
```
*(Or pass your HTTPS storage base URL to prepare for Power BI Service scheduled refresh.)*

Then open `Zippto Night Owl.pbip` in Power BI Desktop, click **Home → Refresh**, verify `Stage3MetricReference` has `34` rows and `Orders_Launch = 173,726`, and save a `.pbix` copy if publishing.

> **Preview note:** Files under `Zippto_Night_Owl_Submission/05_PowerBI/Design_previews_not_screenshots/` and `06_Figma_Design/references/` are **schematic/analytical layout previews**, not captured Power BI Desktop screenshots.

---

## Manual Actions Required Before Final Submission

- [ ] **GitHub repo & live deploy:** Initialize/push to GitHub (if not already pushed) and deploy via Streamlit Community Cloud, Render, or Docker. Replace the `Live Demo URL` placeholder at the top of this README with the verified public URL.
- [ ] **Power BI live publish (optional):** Host the Stage 2–5 CSV/JSON files on HTTPS cloud storage (Azure Blob / SharePoint / S3) or configure an On-premises Data Gateway, run `relink_powerbi.py` with the production root, refresh in Power BI Desktop, verify visuals render, publish to Power BI Service, and set `POWER_BI_REPORT_URL` in your app's secrets/env vars.
- [ ] **Screenshots & demo video:** Capture real rendered screenshots (from the live Streamlit URL and/or refreshed Power BI Desktop) and record a short hackathon walkthrough video.
- [ ] **Data-governance check:** Confirm with the hackathon organizers whether raw record-level CSVs (`stage1/`–`stage2/`) should remain excluded (uncomment the bottom section of `.gitignore`) when publishing to a public repository.
