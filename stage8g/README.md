# Stage 8G handoff

## Deliverables

- [Design specification](figma/design_spec.md), [tokens](figma/tokens.json), [layout manifest](figma/layout_manifest.csv) and six references in figma/references/
- [Slide-by-slide content](canva_slide_content.md) and [structured slide outline](slide_outline.json)
- [Asset inventory](asset_inventory.md), [presentation QA](presentation_qa.md), [automated results](qa_results.json) and [limitations](known_limitations.md)

## Create the Figma design

Create the styles and reusable components described in the design specification. Import the SVGs as locked references, then build editable 1440 × 1052 frames using the layout manifest. Remove the reference footer from the frame and link the navigation components in a prototype.

## Create the Canva presentation

Create a 16:9 presentation. Apply the palette and typography from the design specification. Use the numbered slide copy and speaker notes in canva_slide_content.md. For bars, use the labels, values and units in slide_outline.json. Use separate labelled tables or bridges for the revenue waterfall so that subtotals are not counted twice. Add the source paths as small readable footers. Review the presentation at full size before exporting.

## Reproduce locally

From the project root, with Python and pandas installed, run:

```powershell
python -B stage8g/build_design_refs.py
python -B stage8g/build_deck_content.py
python -B stage8g/validate_package.py
```

These scripts write only Stage 8G outputs. The validation is static and does not execute Power BI. No external upload is required.
