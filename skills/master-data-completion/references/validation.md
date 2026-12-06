# Validation procedure
1. Inspect workbook structure, duplicate headers, required columns, mapping and rule consistency. Structural blockers stop affected processing.
2. Normalize only for comparison according to declared rules; preserve raw cell values and coordinates. Check required/conditional fields, allowed values, fixed values, type, length, leading zeros, whitespace, dates, decimal precision and formula/error cells. Never infer lost digits from scientific notation or Excel rounding. CHAR identifiers stay text; NUMC requires digits and declared width where applicable. SAP conversion exits only when explicitly known and requested.
3. Evaluate dependencies, organizational tuples, composite keys and references across every row. Flag every member of duplicate groups. Missing reference lists mean NOT_CHECKED, not passed. Detect anomalies as warnings only. Distinguish empty from zero. Do not treat optional blank as invalid unless conditional rule applies.
4. Report each issue: sheet, Excel row, cell, field, raw value, code, severity, rule evidence, candidate correction, status. Codes: MANDATORY_MISSING, INVALID_VALUE, INVALID_TYPE, INVALID_LENGTH, INVALID_DEPENDENCY, DUPLICATE_KEY, REFERENCE_MISSING, NOT_CHECKED, TEMPLATE_MISMATCH, RULE_CONFLICT, FORMAT_LOSS, ANOMALY.
5. BLOCKER = structural/unresolvable; ERROR = rule violation; WARNING = review; INFO = observation. Report total rows, unique affected rows, valid rows, unchecked checks, completeness and coverage with denominators. No double counting. Revalidate all modified rows and global keys after correction.

## v0.2 checks
Apply coding-rules.md, views.md and cross-module.md when relevant. Check segment semantics, sequence bounds, approved organizational tuples and shared-table grain. Report unconfirmed metadata and missing checks.

## v0.3 workbook checks
Resolve fields by object/table/code and verify scope against 03 and 06. Validate that each 05 assignment tuple has one of every required component, that text codes exist in 04 under the same object, and all rows are confirmed and evidenced. Flag invalid combinations after a parent selection changes or paste bypasses dropdowns. Missing evidence is NOT_CHECKED for SAP customizing. Validate the confirmed field-selection context, identify contradictory input/data requirements, and withhold input for DISPLAY/HIDDEN. Keep report status and source coordinates. The optional workbook reader covers structure and selected metadata checks only; carry out the full payload checks above before handover.

## v0.3.1 workbook checks
Run the v0.3 organization, scope and field checks on normalized records. On the five-tab workbook, ensure exactly one physical row per assignment type and tuple ID, exactly the expected number and positions of codes, and no unexpected extra slots. Report the actual tab and physical row.
