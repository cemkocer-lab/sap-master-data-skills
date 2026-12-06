# Synthetic coding example
FAMILY=153; MATKL=210; external MATNR pattern three numeric segments of width 3 separated by hyphens. Segment 1 derived from FAMILY; segment 2 from MATKL; segment 3 sequence 320–999 inclusive, step 1, reset by family/group. Unique MATNR at general grain. Rows 2 and 6 duplicate; row 3 valid; row 4 invalid width; row 5 invalid group and source mismatch. No live SAP collision check. These are fictional project rules, not SAP defaults.

Use `requirements-v031.xlsx` the field and rule sections for the confirmed field metadata, allowed family/group and ordered MATNR segments. MARA.FAMILY is an example logical field alias supplied by the project. Hedef Eşleştirme points to the populated fixture's headers. Row 4 also fails the sequence range (32 is below 320).
