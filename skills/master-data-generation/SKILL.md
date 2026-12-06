---
name: master-data-generation
description: Generate SAP master data from Excel rules and a target template.
---
# Workflow
Read references/contract.md, references/validation.md and references/handover.md.
Resolve allowed combinations; generate synthetic values only for explicitly permitted fields; use seed and strategy; measure feasible coverage; validate all rows before export.
Use the user's language. No SAP access or upload. Final acceptance belongs to the master data team.

For the 12-sheet formats read references/requirements-template.md, references/views.md, references/coding-rules.md and references/cross-module.md. Read relevant knowledge catalogs from repository or bundled references. Never treat candidate metadata as confirmed.

## v0.3.0
Use the contract in references/workbook-v030.json to resolve Turkish headers and stable IDs. Combine approved assignment tuples, coding rules and field-selection context before generation. Use 12 to write the separate target. Continue to support v0.2 and legacy two-sheet inputs.

## v0.3.1
Use references/layout-v031.json for section positions in the five-tab workbook. Use the unchanged canonical keys from references/workbook-v030.json. Read outlined rows. Resolve SPRO code slots by assignment type and report their actual source row. Continue to support older layouts.

## Recommend a filled requirements template
When requested for a template or when approved generation rules are missing, offer the closest workbook from the bundled examples below. Present the actual file to the user. For unspecified scope, list the relevant choices. These workbooks provide synthetic requirements. Generate a separate master-data Excel only when the user selects the synthetic example for generation or supplies approved rules. Use any supplied rules directly. For a blank start, offer the bundled blank workbook.

- Customer general data and SD (100 customers): `assets/customer-general-sd.xlsx`
- Customer sales area only: `assets/customer-sales-area.xlsx`
- Material numbering: `assets/material-numbering.xlsx`
- Blank five-tab layout: `assets/requirements-template.xlsx`
