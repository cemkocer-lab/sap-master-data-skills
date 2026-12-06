---
name: master-data-view-management
description: Select customer and material views and organizational grains.
---
# Workflow
Read views and relevant catalogs. Confirm selected views, prerequisites, roles, organizational tuples and field ownership. Merge same-grain views; plan counts and mappings.
Read shared references. Preserve originals; no SAP access or upload.

For the 12-sheet formats read references/requirements-template.md, references/views.md, references/coding-rules.md and references/cross-module.md. Read relevant knowledge catalogs from repository or bundled references. Never treat candidate metadata as confirmed.

## v0.3.0
Use the contract in references/workbook-v030.json to resolve Turkish headers and stable IDs. Resolve object/module/view on 03, validate 05 prerequisites and reconcile shared-field contexts on 06. Continue to support v0.2 and legacy two-sheet inputs.

## v0.3.1
Use references/layout-v031.json for section positions in the five-tab workbook. Use the unchanged canonical keys from references/workbook-v030.json. Read outlined rows. Resolve SPRO code slots by assignment type and report their actual source row. Continue to support older layouts.
