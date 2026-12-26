# Stage 8B — Power BI data architecture

This folder contains a proposed Power BI semantic model, Power Query M scripts, and independent local validation. It does not contain a PBIX or PBIP file. No final DAX measures or report pages have been created.

## Start here

1. Read [model.md](model.md) for table roles and filter behavior.
2. Use [desktop_setup.md](desktop_setup.md) to import the named queries into Power BI Desktop.
3. Use [table_catalog.csv](table_catalog.csv), [column_dictionary.csv](column_dictionary.csv) and [relationships.csv](relationships.csv) as the model specification.
4. Review [store_night_cost.md](store_night_cost.md) before implementing profitability measures.
5. Review [validation/report.md](validation/report.md) for tested results and remaining Desktop checks.

The scripts read the existing Stage 2, 4 and 5 files in place. Change only the pRoot query when the workspace moves. Source files and Stage 1–7 outputs are unchanged.

## Reproduce local checks

From the workspace root, with Python and pandas installed:

```powershell
python -B stage8b/validate_architecture.py
python -B stage8b/transformation_audit.py
```

These scripts write validation outputs only inside stage8b/validation. The first script checks actual source data and the second records row-flow and M delimiter checks. They do not run Power Query. A future refresh can legitimately change snapshot counts and will require an updated approved baseline.

## Query files

Each .pq file is one Power Query expression. Create a blank query with the filename as its name, then paste the file contents into Advanced Editor. Functions and staging queries should have load disabled. See desktop_setup.md for dependencies and the exact load list.


Run the relationship-key and hourly allocation checks as well

```powershell
python -B stage8b/validate_relationships.py
```

The local validation was run with pandas 2.3.3. The relationship audit uses the current snapshot's date range and should be reviewed when the source horizon changes.
