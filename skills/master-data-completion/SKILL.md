---
name: master-data-completion
description: Complete missing SAP master data fields with approved rules.
---
# Workflow
Read references/contract.md, references/validation.md and references/handover.md.
Identify blanks; fill only uniquely determined or explicitly approved values; leave ambiguous fields unresolved; log and revalidate.
Use the user's language. No SAP access or upload. Final acceptance belongs to the master data team.

For the 12-sheet formats read references/requirements-template.md, references/views.md, references/coding-rules.md and references/cross-module.md. Read relevant knowledge catalogs from repository or bundled references. Never treat candidate metadata as confirmed.

## v0.3.0
Use the contract in references/workbook-v030.json to resolve Turkish headers and stable IDs. Check approved assignment and effective field status before filling blanks. Leave DISPLAY/HIDDEN inputs unchanged. Continue to support v0.2 and legacy two-sheet inputs.

## v0.3.1
Use references/layout-v031.json for section positions in the five-tab workbook. Use the unchanged canonical keys from references/workbook-v030.json. Read outlined rows. Resolve SPRO code slots by assignment type and report their actual source row. Continue to support older layouts.
