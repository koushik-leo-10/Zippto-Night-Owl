"""Assemble a new local submission folder without copying record-level inputs."""
from pathlib import Path
import csv
import json
import shutil
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
HERE = ROOT / "stage8h"
DEST = ROOT / "Zippto_Night_Owl_Submission"
if DEST.exists():
    raise SystemExit("Submission folder already exists. Choose a new destination before rebuilding.")
DEST.mkdir()
manifest = []

def copy(source, target, status="Completed and verified", notebook=False):
    src, dst = ROOT / source, DEST / target
    dst.parent.mkdir(parents=True, exist_ok=True)
    if notebook:
        data = json.loads(src.read_text(encoding="utf-8-sig"))
        for cell in data.get("cells", []):
            if cell.get("cell_type") == "code":
                cell["outputs"] = []
                cell["execution_count"] = None
        data.get("metadata", {}).pop("widgets", None)
        dst.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    else:
        shutil.copy2(src, dst)
    manifest.append([target, source, status, "Outputs cleared" if notebook else "Copy"])

def tree(source, target, status="Completed and verified", suffixes=None):
    base = ROOT / source
    for p in sorted(base.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and (suffixes is None or p.suffix in suffixes):
            copy(p.relative_to(ROOT).as_posix(), (Path(target) / p.relative_to(base)).as_posix(), status)

for src in ("stage1/README.md", "stage1/original/README.md", "stage1/original/questions.md",
            "stage1/problem_overview_text.txt"):
    copy(src, "01_Project_Overview/" + src.replace("/", "_"))
for src in ("stage2/README.md", "stage2/audit/data_quality.md", "stage2/audit/data_quality.csv",
            "stage2/audit/row_flow.csv", "stage2/audit/validation.md",
            "stage2/processed/city_mapping.csv", "stage2/processed/cost_sheet.json",
            "stage2/processed/cost_rider_by_hour.csv"):
    copy(src, "02_Data_and_Documentation/" + src.replace("/", "_"))
for src in ("stage3/queries.sql", "stage3/schema.sql", "stage3/views.sql",
            "stage3/answers.md", "stage3/query_guide.md", "stage3/final_metrics.csv",
            "stage4/analysis.sql", "stage4/break_even.sql", "stage4/reports.sql", "stage4/views.sql"):
    copy(src, "03_SQL_Analysis/" + src.replace("/", "_"))
tree("stage3/individual_queries", "03_SQL_Analysis/individual_queries")
for name in ("stage1_extract.py", "stage1_profile.py", "stage1_checks.py", "stage2_clean.py",
             "stage3_run.py", "stage3_report.py", "stage4_run.py", "stage4_make_notebook.py",
             "stage5_run.py", "stage5_make_notebook.py", "stage7_report.py",
             "stage8h/run_isolated_checks.py", "stage8h/validate_sql_and_inventory.py",
             "stage8h/check_presentation.py", "stage8g/build_deck_content.py",
             "stage8h/check_streamlit.py", "stage8h/validate_submission.py",
             "stage8h/build_submission.py", "stage8h/verify_originals.py",
             "stage8g/build_design_refs.py", "stage8g/validate_package.py"):
    copy(name, "04_Python_Analysis/" + name.replace("/", "_"))
for name in ("stage4/contribution_margin.ipynb", "stage5/experiment_analysis.ipynb"):
    copy(name, "04_Python_Analysis/" + Path(name).name, notebook=True)
tree("dashboard", "04_Python_Analysis/Streamlit_reference", "Completed but not runtime-verified",
     suffixes={".py", ".md", ".txt", ".toml", ".json", ".csv"})
for name in ("stage4/README.md", "stage5/README.md", "stage5/balance_report.md",
             "stage5/statistical_results.csv", "stage5/confidence_intervals.csv",
             "stage5/randomization.json", "stage5/novelty_tests.json",
             "stage5/night_economics_test.json", "stage5/dashboard_groups.csv",
             "stage5/dashboard_weekly.csv", "stage5/weekly_contrasts.csv",
             "stage4/revenue_waterfall.csv", "stage4/profitability_city_period.csv",
             "stage4/profitability_hour_band.csv", "stage4/break_even.csv",
             "stage4/refund_sensitivity.csv"):
    copy(name, "04_Python_Analysis/References/" + name.replace("/", "_"))
tree("stage8f/project", "05_PowerBI/project", "Completed but not runtime-verified")
copy("stage8h/relink_powerbi.py", "05_PowerBI/relink_powerbi.py")
tree("stage8b/power_query", "05_PowerBI/Power_Query", "Completed but not runtime-verified")
for name in ("stage8b/model.md", "stage8b/model.mmd", "stage8b/store_night_cost.md",
             "stage8b/desktop_setup.md", "stage8c/measures.dax", "stage8c/FrequencyBands.dax",
             "stage8c/measure_catalog.md", "stage8c/definitions_and_scope.md",
             "stage8c/experiment_analysis.md", "stage8c/implementation.md",
             "stage8c/queries/reconcile.dax", "stage8f/desktop_checklist.md",
             "stage8f/model_review.md", "stage8f/known_issues.md", "stage8e/navigation_and_filters.md",
             "stage8e/tooltips.md"):
    copy(name, "05_PowerBI/Documentation/" + name.replace("/", "_"),
         "Completed but not runtime-verified")
tree("stage8g/figma", "06_Figma_Design", "Partially completed")
for name in ("stage8g/canva_slide_content.md", "stage8g/slide_outline.json",
             "stage8g/presentation_qa.md", "stage8g/asset_inventory.md",
             "stage8g/known_limitations.md"):
    copy(name, "07_Canva_Presentation/" + Path(name).name, "Partially completed")
tree("stage8d/previews", "05_PowerBI/Design_previews_not_screenshots", "Completed and verified")
tree("output/pdf", "08_Executive_Memo")
for name in ("stage8h/analytical_validation.md", "stage8h/reconciliation.md",
             "stage8h/experiment_review.md", "stage8h/readiness_and_score.md",
             "stage8h/final_report.md"):
    copy(name, "09_Validation_and_QA/" + Path(name).name)
tree("stage8h/validation", "09_Validation_and_QA/evidence")
copy("stage8h/README.md", "10_Final_README/Source_workspace_readme.md")
copy("stage8h/submission_readme.md", "README.md")

schema = []
for folder in ("stage1/original", "stage2/processed"):
    for p in sorted((ROOT / folder).glob("*.csv")):
        frame = pd.read_csv(p)
        for col, dtype in frame.dtypes.items():
            schema.append([folder + "/" + p.name, col, str(dtype), len(frame),
                           int(frame[col].isna().sum())])
with (DEST / "02_Data_and_Documentation/schema_dictionary.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["source", "column", "pandas_inferred_type", "rows", "missing"])
    w.writerows(schema)
with (DEST / "09_Validation_and_QA/deliverable_manifest.csv").open("w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["submission_path", "source_path", "status", "action"])
    w.writerows(manifest)
print(f"Created {DEST.name} with {len(manifest)} copied artifacts.")
