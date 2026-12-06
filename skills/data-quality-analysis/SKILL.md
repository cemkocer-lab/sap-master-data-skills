---
name: data-quality-analysis
description: Profile SAP master data quality and distributions.
---
# Workflow
Read references/contract.md, references/validation.md and references/handover.md.
Calculate completeness, validity, uniqueness and coverage with explicit denominators; label anomalies as warnings; report unchecked checks.
Use the user's language. No SAP access or upload. Final acceptance belongs to the master data team.

For the 12-sheet formats read references/requirements-template.md, references/views.md, references/coding-rules.md and references/cross-module.md. Read relevant knowledge catalogs from repository or bundled references. Never treat candidate metadata as confirmed.

## v0.3.0
Use the contract in references/workbook-v030.json to resolve Turkish headers and stable IDs. Group quality metrics by confirmed object/table/grain and distinguish excluded DISPLAY/HIDDEN inputs in completeness denominators. Continue to support v0.2 and legacy two-sheet inputs.

## v0.3.1
Use references/layout-v031.json for section positions in the five-tab workbook. Use the unchanged canonical keys from references/workbook-v030.json. Read outlined rows. Resolve SPRO code slots by assignment type and report their actual source row. Continue to support older layouts.
