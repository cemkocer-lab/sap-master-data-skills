---
name: master-data-template-designer
description: Recommend filled example SAP master data requirements workbooks and create editable templates.
---
# Workflow
Read requirements-template and views. Ask only missing scope. Recommend an applicable filled example or provide a blank workbook when requested. Use confirmed project requirements for any project-specific workbook. Explain required user inputs and return workflow.
Read shared references. Preserve originals; no SAP access or upload.

For the 12-sheet formats read references/requirements-template.md, references/views.md, references/coding-rules.md and references/cross-module.md. Read relevant knowledge catalogs from repository or bundled references. Never treat candidate metadata as confirmed.

## v0.3.0
Use the contract in references/workbook-v030.json to resolve Turkish headers and stable IDs. Use the v0.3 workbook; retain all 12 sheet IDs, localized headers, formulas, named lists, ranges and style. Copy the template and leave project selections blank. Continue to support v0.2 and legacy two-sheet inputs.

## v0.3.1
Use references/layout-v031.json for section positions in the five-tab workbook. Use the unchanged canonical keys from references/workbook-v030.json. Read outlined rows. Resolve SPRO code slots by assignment type and report their actual source row. Continue to support older layouts.
Default to the five-tab template and retain its section links, row groups, validations and formulas.

## Recommend a filled requirements template
When requested for a template or when approved generation rules are missing, offer the closest workbook from the bundled examples below. Present the actual file to the user. For unspecified scope, list the relevant choices. These workbooks provide synthetic requirements. Generate a separate master-data Excel only when the user selects the synthetic example for generation or supplies approved rules. Use any supplied rules directly. For a blank start, offer the bundled blank workbook.

- Customer general data and SD (100 customers): `assets/customer-general-sd.xlsx`
- Customer sales area only: `assets/customer-sales-area.xlsx`
- Material numbering: `assets/material-numbering.xlsx`
- Blank five-tab layout: `assets/requirements-template.xlsx`
