# Requirements workbooks

Use a project copy. The following layout describes the historical v0.3.0 format. The 12 numbered sheet IDs are unchanged. The Turkish headers are on row 4 and entries start on row 5. Light-blue cells accept entries and gray columns derive candidate metadata or technical IDs. Filters, dropdowns and formulas cover rows 5–1000. For larger inputs extend the validation and formula ranges deliberately. Keep identifier, organizational and reference codes as text, including leading zeros. Dropdowns use a bundled candidate catalog. Re-select child values after changing a parent, including after bulk paste.

| Tab | Purpose | Consultant input |
|---|---|---|
| 01 | Proje ve SAP sistem kapsamı | Project, actual product/release, purpose, mode, language and separate target template |
| 02 | Ana veri nesnesi ve işlem kapsamı | CUSTOMER (BP/customer) or MATERIAL, selection, operation, quantity and internal/external numbering |
| 03 | SAP görünümleri ve kayıt anahtarları | Object → module → view, selection, requirement and owner. Validate suggested tables and grain on the target release |
| 04 | Organizasyon birimleri ve kodları | Declare each relevant SAP organization unit/code per object. The technical identifier is mapped from its label |
| 05 | SPRO organizasyon tayinleri | Assignment → component. Reuse the same text tuple ID for all members. Record confirmation and evidence on each row |
| 06 | Alan kataloğu ve alan seçim statüsü | Confirm table/field, data requirement, datatype, length, key, fixed value and field status with context |
| 07 | İzinli alan değerleri | Object → SAP table → field. Supply exact text values and optional group; put dependent permissions on 09 |
| 08 | Numara tayini ve kod segmentleri | Numbering field, ordered segments, sources, width, separator, sequence, padding, scope and reserved values |
| 09 | SAP alan bağımlılıkları | Source/target table and field, rule and predicate group, operator/value, action and confirmed join keys |
| 10 | Test verisi üretim parametreleri | Object, qualified field if needed, generation strategy, parameters and seed |
| 11 | Referans ana veri kayıtları | Object, reference set, existing record ID, field and value |
| 12 | Hedef yükleme şablonu eşleştirmesi | Source table/field, actual target sheet/header and boundaries, confirmed transform |

The dynamic view and field lists are candidate guidance. Use the exact technical ID for a project field missing from the catalog. Confirm its table, view and case-sensitive spelling on 06 before using it on 07, 09 or 12. The gray field description shows the catalog label when known. Document a custom field meaning in the project field rule or supplied DDIC extract.

## Organizational assignments

The path on 05 is an IMG activity hint for ECC or S/4HANA on-premise/private edition. Activity names and availability vary by release. Storage-location and valuation relationships can come from definitions or derived configuration. Store the actual activity or extract ID in Control Evidence. For example, SALES_AREA requires VKORG, VTWEG and SPART, and SALES_PLANT requires VKORG, VTWEG and WERKS. See the full membership matrix in `workbook-v030.json`. Suppliers and other object types are outside the inherited object scope.

Within an assignment ID, rows with the same tuple ID form one AND tuple, regardless of row order. Different tuple IDs are alternatives. Each required component occurs exactly once. Match text codes to 04 under a common object across the tuple. Use a tuple for an object only when every component has that scope and every row is confirmed with evidence. Never create products of independently listed codes. Confirm plant/company, valuation and purchasing assignments against the actual organizational design. Cross-company sales may be valid when configured. Purchasing organization/company-code assignment is scenario-dependent.

## Field selection

`REQUIRED` = required input, `OPTIONAL` = optional input, `DISPLAY` = display-only, `HIDDEN` = suppressed. This is separate from the workbook data requirement `YES/NO/CONDITIONAL` and from the key flag. Confirm the effective status for the operation and relevant influencing settings (for example BP role, customer account group, material type, field reference or transaction). Record context and evidence, and resolve differences before generation. DISPLAY and HIDDEN exclude generation or correction input in that context. An existing system-filled value may still be readable or a join key. No status is inferred from a DDIC key, neighboring view or release. If several contexts apply, determine the intended context before evaluating a record.

## Rules and compatibility

`workbook-v030.json` maps visible headers to canonical field keys. Resolve values from editable choices and declared catalogs. Derived cells are convenience output and must not be used as rule authority. See contract.md for compatibility. Dependency rows sharing Rule ID and Predicate Group are AND; groups are OR. Operators EQ, NE, IN, IS_BLANK. IN expects an explicit JSON array. REQUIRE means target nonblank or equal to the supplied target value. ALLOW admits matching permitted values, and FORBID rejects matching target values. Check reference coverage and explicitly confirm joins across tables. Allowed values preserve case and text. Reference records group by object, reference set and record ID. Keep requirements files separate from upload templates.

## v0.3.1 · Five-tab workbook

Use `layout-v031.json` for the five physical tabs, section header rows, and capacities. Map section numbers back to the stable field keys in `workbook-v030.json`. Use section links on row 4 to navigate and the outline plus sign to open more candidate or input rows. Preserve collapsed rows and read all rows in each declared section, including hidden rows.

| Workbook tab | Sections in order |
|---|---|
| Proje ve Kapsam | Project, object selection, SAP view selection |
| Organizasyon ve SPRO | Organization codes, SPRO assignments |
| Alanlar ve Değerler | Confirmed SAP field metadata/selection, allowed values |
| Kurallar ve Referanslar | Dependencies, numbering segments, generation, references |
| Hedef Eşleştirme | Target workbook mappings |

Each SPRO combination is one row. Select the assignment type first, then enter text values in Kod 1–Kod 4 following the generated Bileşen sırası. Leave extra slots blank. Register the same text codes in Organizasyon kodları and record confirmation and its evidence. Read the required component order from the assignment catalog and expand the row to the canonical tuple components. Use the single physical source row in reports. Recheck code slots when the assignment changes. On legacy 12-tab files, continue to read one component per row, grouped by assignment and tuple ID. The original two-tab contract remains available.
