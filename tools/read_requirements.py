"""Read requirements into stable field keys and check explicitly confirmed metadata.

This is a workbook check. It does not validate payloads against a live SAP system.
"""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import re

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / "core/workbook-v030.json").read_text())
SHEETS = SCHEMA["sheets"]
LAYOUT = json.loads((ROOT / "core/layout-v031.json").read_text())
COMPACT_SECTIONS = {i: name for name, _, sections in LAYOUT["tabs"] for i in sections}
COMPACT_VERSION = LAYOUT["version"]
LOOKUP_KEYS = {
    "Org Technical Field", "IMG Activity", "Technical Field",
    "Target Technical Field", "Source Technical Field",
}
PROJECT = [
    "Project", "SAP Release", "Purpose", "Mode", "Output Language",
    "Target Template", "Workbook Version",
]
ASSIGNMENTS = {row[0]: frozenset(row[3].split()) for row in SCHEMA["assignments"]}
ORG_CODES = {label: code for code, label in SCHEMA["org_labels"].items()}
VIEWS = {(obj, label): view for obj, view, label in SCHEMA["view_labels"]}
CATALOG = {(r[0], r[1], r[2]) for r in SCHEMA["views"]}
OBJECTS = {"MATERIAL", "CUSTOMER"}
STATUSES = {"REQUIRED", "OPTIONAL", "DISPLAY", "HIDDEN"}

def token(value):
    """Read the stable identifier inside the selected display label."""
    match = re.fullmatch(r".+ \[([A-Z0-9_]+)\]", str(value))
    return match[1] if match else value

def normalize_record(index, record, version):
    if index in {4,5} and "Org Field" in record:
        label = record["Org Field"]
        record["Org Field"] = ORG_CODES.get(label, label)
    object_name = record.get("Object")
    if index in {3,6} and "View" in record:
        record["View"] = VIEWS.get((object_name, record["View"]), record["View"])
    for key in ("Mapping ID", "Field", "Source Field", "Target Field", "Field Selection Status"):
        if key in record and index in {5,6,7,9,12}:
            record[key] = token(record[key])
    if index == 3 and version in {"0.3.0", COMPACT_VERSION}:
        candidates = next((r for r in SCHEMA["views"] if tuple(r[:3]) == (
            object_name, record.get("Module"), record.get("View"))), None)
        if candidates:
            record.update(zip(("Candidate Tables", "Candidate Grain"), candidates[3:5]))


def read_compact(workbook):
    """Read the five-tab layout and expand the single-row SPRO assignments."""
    expected_tabs = [name for name, _, _ in LAYOUT["tabs"]]
    if workbook.sheetnames != expected_tabs:
        raise ValueError("Unexpected five-tab requirements layout")
    result = {}
    for index, legacy in enumerate(SHEETS, 1):
        section = LAYOUT["sections"][str(index)]
        sheet = workbook[COMPACT_SECTIONS[index]]
        columns = section.get("labels", legacy["labels"])
        header_row = section["row"] + 1
        header = next(sheet.iter_rows(min_row=header_row, max_row=header_row, max_col=len(columns), values_only=True))
        if list(header) != columns:
            raise ValueError(f"{sheet.title}!A{header_row}: inconsistent section headers")
        keys = legacy["keys"] if index != 5 else [
            "Mapping ID", "Tuple ID", "Components", "Code 1", "Code 2", "Code 3", "Code 4",
            "Assignment Confirmed", "Evidence", "IMG Activity",
        ]
        computed = {3: {"Candidate Tables", "Candidate Grain"}, 5: {"Components"}, 6: {"Description"}}.get(index, set())
        records = []
        first = header_row + 1
        for number, cells in enumerate(sheet.iter_rows(
            min_row=first, max_row=first + section["capacity"] - 1, max_col=len(columns),
        ), first):
            record = {"_row": number}
            for key, cell in zip(keys, cells):
                if key in LOOKUP_KEYS | computed:
                    continue
                if cell.data_type in {"f", "e"}:
                    raise ValueError(f"{sheet.title}!{cell.coordinate}: formula/error in input column")
                if cell.value is not None:
                    record[key] = cell.value
            if len(record) == 1:
                continue
            if index == 1:
                record["Parameter"] = PROJECT[number - first]
            normalize_record(index, record, COMPACT_VERSION)
            if index == 5:
                assignment = next((r for r in SCHEMA["assignments"] if r[0] == record.get("Mapping ID")), None)
                fields = assignment[3].split() if assignment else []
                slots = [record.pop(f"Code {i}", None) for i in range(1, 5)]
                components = [
                    {**record, "Org Field": fields[i] if i < len(fields) else None, "Value": value}
                    for i, value in enumerate(slots) if value is not None
                ]
                records.extend(components or [record])
            else:
                records.append(record)
        result[index] = records
    if not any(row.get("Parameter") == "Workbook Version" and row.get("Value") == COMPACT_VERSION for row in result[1]):
        raise ValueError("Invalid five-tab workbook version marker")
    return COMPACT_VERSION, result


def read(path):
    """Normalize the five-tab, twelve-tab and original two-tab contracts."""
    with Path(path).open("rb") as stream:
        workbook = load_workbook(stream, read_only=True, data_only=False)
        if {"Field Definitions", "Field Values"} <= set(workbook.sheetnames):
            result = {}
            for name in ["Field Definitions", "Field Values"]:
                header, *rows = workbook[name].values
                result[name] = [dict(zip(header, row)) for row in rows if any(v is not None for v in row)]
            return "legacy", result
        if any(name in workbook for name, _, _ in LAYOUT["tabs"]):
            return read_compact(workbook)
        missing = [s["name"] for s in SHEETS if s["name"] not in workbook]
        if missing:
            raise ValueError(f"Missing requirements sheets: {', '.join(missing)}")
        version = "0.3.0" if workbook[SHEETS[0]["name"]]["B11"].value == "0.3.0" else "0.2"
        header_row = SCHEMA["header_row"] if version == "0.3.0" else 1
        result = {}
        for index, spec in enumerate(SHEETS, 1):
            sheet = workbook[spec["name"]]
            header = next(sheet.iter_rows(min_row=header_row, max_row=header_row, max_col=len(spec["keys"]) if version == "0.3.0" else None, values_only=True))
            expected = spec["labels"] if version == "0.3.0" else spec["keys"]
            if header[0] != expected[0]:
                raise ValueError(f"{sheet.title}!A{header_row}: unexpected header or version")
            populated_headers = [name for name in header if name is not None]
            if len(set(populated_headers)) != len(populated_headers):
                raise ValueError(f"{sheet.title}!{header_row}: duplicate headers")
            required = {
                label for label, key in zip(expected, spec["keys"])
                if version == "0.3.0" or key not in LOOKUP_KEYS | {
                    "Assignment Confirmed", "Evidence", "Field Selection Status", "Field Selection Context",
                }
            }
            if not required <= set(populated_headers):
                raise ValueError(f"{sheet.title}!{header_row}: missing {required - set(populated_headers)}")
            columns = [(header.index(label), key) for label, key in zip(expected, spec["keys"]) if label in header]
            records = []
            computed = set()
            if version == "0.3.0":
                computed = {3: {"Candidate Tables", "Candidate Grain"}, 6: {"Description"}}.get(index, set())
            for number, cells in enumerate(sheet.iter_rows(min_row=header_row + 1, max_col=len(spec["keys"])), header_row + 1):
                record = {"_row": number}
                for col, key in columns:
                    if key in LOOKUP_KEYS | computed:
                        continue
                    cell = cells[col]
                    if cell.data_type in {"f", "e"}:
                        raise ValueError(f"{sheet.title}!{cell.coordinate}: formula/error in input column")
                    if cell.value is not None:
                        record[key] = cell.value
                if len(record) == 1:
                    continue
                if index == 1 and version == "0.3.0":
                    if number >= header_row + 1 + len(PROJECT):
                        continue
                    record["Parameter"] = PROJECT[number - header_row - 1]
                normalize_record(index, record, version)
                records.append(record)
            result[index] = records
        return version, result

def check(version, tables):
    """Return layout-level issues. Legacy business validation remains skill-owned."""
    if version not in {"0.3.0", COMPACT_VERSION}:
        return []
    issues = []

    def issue(sheet, row, code, message):
        name = COMPACT_SECTIONS[sheet] if version == COMPACT_VERSION else SHEETS[sheet - 1]["name"]
        issues.append({"sheet": name, "row": row, "code": code, "message": message})

    for index, rows in tables.items():
        for row in rows:
            if "Object" in row and row["Object"] not in OBJECTS:
                issue(index, row["_row"], "INVALID_OBJECT", "Use CUSTOMER or MATERIAL")

    for row in tables[3]:
        if row.get("Selected") == "YES" and tuple(row.get(k) for k in ("Object","Module","View")) not in CATALOG:
            issue(3, row["_row"], "INVALID_VIEW_CONTEXT", "Check the object, module and view combination")

    org = defaultdict(set)
    for row in tables[4]:
        field, value = row.get("Org Field"), row.get("Value")
        if field not in ORG_CODES.values() or not isinstance(value, str) or not value.strip():
            issue(4, row["_row"], "INVALID_ORG_CODE", "Select an org unit and enter its code as text")
        elif row.get("Object") in OBJECTS:
            org[field, value].add(row["Object"])
        else:
            issue(4, row["_row"], "INVALID_OBJECT", "Enter organization codes per object")
    tuples = defaultdict(list)
    for row in tables[5]:
        mapping = row.get("Mapping ID")
        tuple_id = row.get("Tuple ID")
        if mapping not in ASSIGNMENTS or not isinstance(tuple_id, str) or not tuple_id.strip():
            issue(5, row["_row"], "INVALID_ASSIGNMENT_ID", "Select a mapping type and enter a text tuple ID")
            continue
        tuples[mapping, tuple_id].append(row)
    for (mapping, _), rows in tuples.items():
        if version == COMPACT_VERSION and len({row["_row"] for row in rows}) != 1:
            issue(5, rows[0]["_row"], "DUPLICATE_ASSIGNMENT_ID", "Use one row per mapping type and tuple ID")
        fields = [row.get("Org Field") for row in rows]
        if set(fields) != ASSIGNMENTS[mapping] or len(fields) != len(ASSIGNMENTS[mapping]):
            issue(5, rows[0]["_row"], "INVALID_ASSIGNMENT_COMPONENTS", "Enter each required component exactly once")
        confirmations = {row.get("Assignment Confirmed") for row in rows}
        if confirmations != {"YES"}:
            issue(5, rows[0]["_row"], "ASSIGNMENT_UNCONFIRMED", "All component rows must be confirmed to use the tuple")
        scopes = []
        for row in rows:
            objects = org.get((row.get("Org Field"), row.get("Value")), set())
            scopes.append(objects)
            if not objects:
                issue(5, row["_row"], "ORG_VALUE_NOT_LISTED", "Enter the exact text code on sheet 04")
            if row.get("Assignment Confirmed") == "YES" and not row.get("Evidence"):
                issue(5, row["_row"], "ASSIGNMENT_EVIDENCE_MISSING", "Enter the customizing reference or source")
        if all(scopes) and not set.intersection(*scopes):
            issue(5, rows[0]["_row"], "ASSIGNMENT_SCOPE_CONFLICT", "Enter all components under at least one common object")
    confirmed = {}
    for row in tables[6]:
        if row.get("Confirmed") != "YES":
            continue
        status, required = row.get("Field Selection Status"), row.get("Required")
        key = tuple(row.get(k) for k in ("Object", "Table", "Field"))
        if not all(key) or not row.get("View"):
            issue(6, row["_row"], "FIELD_MAPPING_MISSING", "Specify object, view, SAP table and field")
            continue
        if status not in STATUSES or not row.get("Field Selection Context"):
            issue(6, row["_row"], "FIELD_STATUS_UNCONFIRMED", "Specify field selection status and its SAP context")
        if ((status in {"DISPLAY", "HIDDEN"} and required in {"YES", "CONDITIONAL"}) or
            (status == "REQUIRED" and required == "NO")):
            issue(6, row["_row"], "FIELD_STATUS_CONFLICT", "Reconcile data mandatory flag with field selection for this operation")
        state = (status, required, row.get("Type"), row.get("Length"), row.get("Key"), row.get("Fixed Value"))
        context_key = key + (row.get("Field Selection Context"),)
        if context_key in confirmed and confirmed[context_key] != state:
            issue(6, row["_row"], "CONFLICTING_FIELD_DEFINITION", "Reconcile shared field metadata in the same selection context")
        confirmed[context_key] = state
    field_keys = {key[:3] for key in confirmed}
    for index, pairs in {7: [("Table","Field")], 9: [("Target Table","Target Field"), ("Source Table","Source Field")],
                         12: [("Source Table","Source Field")]}.items():
        for row in tables[index]:
            for table, field in pairs:
                if (row.get("Object"), row.get(table), row.get(field)) not in field_keys:
                    issue(index, row["_row"], "UNCONFIRMED_FIELD", f"Confirm {row.get(table)}.{row.get(field)} on sheet 06")
    return issues

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    args = parser.parse_args()
    try:
        version, tables = read(args.workbook)
        issues = check(version, tables)
    except (ValueError, OSError) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps({"version": version, "issues": issues}, ensure_ascii=False, indent=2))
    return int(bool(issues))

if __name__ == "__main__":
    raise SystemExit(main())
