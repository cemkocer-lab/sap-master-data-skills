---
name: master-data-cross-module-validation
description: Validate cross-module master data consistency.
---
# Workflow
Read cross-module and views. Join by confirmed keys, evaluate supplied rules across all rows, report missing references as NOT_CHECKED and block affected readiness.
Read shared references. Preserve originals; no SAP access or upload.

For the 12-sheet formats read references/requirements-template.md, references/views.md, references/coding-rules.md and references/cross-module.md. Read relevant knowledge catalogs from repository or bundled references. Never treat candidate metadata as confirmed.

## v0.3.0
Use the contract in references/workbook-v030.json to resolve Turkish headers and stable IDs. Evaluate approved IMG tuples at the correct grain and report missing evidence or component codes with coordinates. Continue to support v0.2 and legacy two-sheet inputs.

## v0.3.1
Use references/layout-v031.json for section positions in the five-tab workbook. Use the unchanged canonical keys from references/workbook-v030.json. Read outlined rows. Resolve SPRO code slots by assignment type and report their actual source row. Continue to support older layouts.
