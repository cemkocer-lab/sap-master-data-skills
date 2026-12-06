---
name: master-data-comparison
description: Compare two SAP master data workbooks.
---
# Workflow
Read references/contract.md, references/validation.md and references/handover.md.
Confirm key and mapping; detect duplicate keys before comparison; report added, removed and changed fields; do not modify inputs.
Use the user's language. No SAP access or upload. Final acceptance belongs to the master data team.

For the 12-sheet formats read references/requirements-template.md, references/views.md, references/coding-rules.md and references/cross-module.md. Read relevant knowledge catalogs from repository or bundled references. Never treat candidate metadata as confirmed.

## v0.3.0
Use the contract in references/workbook-v030.json to resolve Turkish headers and stable IDs. Resolve localized fields to canonical qualified IDs before comparing. Confirm the same organizational grain in both inputs. Continue to support v0.2 and legacy two-sheet inputs.

## v0.3.1
Use references/layout-v031.json for section positions in the five-tab workbook. Use the unchanged canonical keys from references/workbook-v030.json. Read outlined rows. Resolve SPRO code slots by assignment type and report their actual source row. Continue to support older layouts.
