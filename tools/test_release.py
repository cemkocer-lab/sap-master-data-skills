"""Offline regression suite for requirements v0.3.0 and supplied payload fixtures."""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import re
import unittest
from zipfile import ZipFile

from openpyxl import load_workbook

from read_requirements import ASSIGNMENTS, ROOT, SCHEMA, check, read

TEMPLATE = ROOT / "evaluations/fixtures/requirements-v030.xlsx"
CUSTOMER = ROOT / "examples/customer-sales-area"
MATERIAL = ROOT / "examples/material-numbering"

class ReleaseTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.book = load_workbook(TEMPLATE)
        cls.customer = read(CUSTOMER / "requirements-v030.xlsx")
        cls.material = read(MATERIAL / "requirements-v030.xlsx")

    def test_blank_workbook(self):
        version, rows = read(TEMPLATE)
        self.assertEqual(version, "0.3.0")
        self.assertEqual(len(rows), 12)
        self.assertEqual(len(rows[3]), len(SCHEMA["views"]))
        self.assertEqual(len(rows[6]), len(SCHEMA["fields"]))
        self.assertFalse(any(row.get("Selected") for i in (2,3) for row in rows[i]))
        self.assertFalse(any(row.get("Confirmed") for row in rows[6]))
        self.assertEqual(check(version, rows), [])

    def test_workbook_structure(self):
        with ZipFile(TEMPLATE) as archive:
            self.assertIsNone(archive.testzip())
        self.assertEqual(self.book.sheetnames, [s["name"] for s in SCHEMA["sheets"]])
        for i, (worksheet, spec) in enumerate(zip(self.book, SCHEMA["sheets"]), 1):
            self.assertEqual([worksheet.cell(4, c).value for c in range(1, len(spec["labels"])+1)], spec["labels"])
            self.assertEqual(worksheet.freeze_panes, "A5")
            self.assertTrue(worksheet.data_validations.dataValidation)
            if i > 1:
                self.assertTrue(worksheet.auto_filter.ref.endswith("1000"))
        self.assertTrue(self.book.worksheets[0].column_dimensions["AA"].hidden)
        self.assertTrue(self.book.worksheets[5].conditional_formatting)
        self.assertEqual(self.book.worksheets[3]["C5"].number_format, "@")
        self.assertEqual(self.book.worksheets[4]["D5"].number_format, "@")

    def test_dependent_lists_and_formula_sources(self):
        names = self.book.defined_names
        for mapping, codes in ASSIGNMENTS.items():
            sheet, ref = next(names[f"dva_{mapping}"].destinations)
            values = {cell.value for row in self.book[sheet][ref] for cell in row}
            self.assertEqual(values, {SCHEMA["org_labels"][code] for code in codes})
        org_map = self.book.worksheets[4]
        dependency = next(d for d in org_map.data_validations.dataValidation if "C5" in d)
        self.assertIn("INDIRECT", dependency.formula1)
        self.assertIn("$A5", dependency.formula1)
        self.assertIn("dva_", dependency.formula1)
        self.assertFalse(dependency.showDropDown)
        for s, c in [(2,"D"),(2,"E"),(3,"E"),(4,"E"),(4,"F"),(5,"M"),(6,"G"),(8,"M"),(8,"N"),(11,"I")]:
            for row in (5,1000):
                self.assertEqual(self.book.worksheets[s][f"{c}{row}"].data_type, "f")

    def test_positive_workbooks_and_legacy(self):
        for version, rows in [self.customer, self.material]:
            self.assertEqual(check(version, rows), [])
        for source in [ROOT / "templates/input-template.xlsx", CUSTOMER / "rules.xlsx"]:
            self.assertEqual(read(source)[0], "legacy")
        self.assertIn("00", {r["Value"] for r in self.customer[1][4]})

    def test_spro_tuple_order_and_invalid_components(self):
        version, rows = deepcopy(self.customer)
        rows[5].reverse()
        self.assertFalse(check(version, rows))
        rows[5][0]["Org Field"] = "BUKRS"
        rows[5][0]["Value"] = "9999"
        rows[5][0]["Assignment Confirmed"] = "NO"
        self.assertTrue({"INVALID_ASSIGNMENT_COMPONENTS", "ORG_VALUE_NOT_LISTED", "ASSIGNMENT_UNCONFIRMED"} <=
                        {i["code"] for i in check(version, rows)})

    def test_field_status_and_stale_selection(self):
        version, rows = deepcopy(self.customer)
        row = next(r for r in rows[6] if r.get("Confirmed") == "YES")
        row.pop("Field Selection Context")
        row["Field Selection Status"] = "HIDDEN"
        rows[12][0]["Source Table"] = "MARA"
        rows[3][0]["Selected"] = "YES"
        rows[3][0]["Module"] = "MM"
        self.assertTrue({"FIELD_STATUS_UNCONFIRMED", "FIELD_STATUS_CONFLICT", "UNCONFIRMED_FIELD", "INVALID_VIEW_CONTEXT"} <=
                        {i["code"] for i in check(version, rows)})

    def test_customer_payload_expectations(self):
        _, data = self.customer
        fields = [r for r in data[6] if r.get("Confirmed") == "YES"]
        rules = data[9]
        allowed = {}
        for rule in data[7]:
            allowed.setdefault(rule["Field"], set()).add(rule["Value"])

        def verify(file):
            header, *records = load_workbook(file, read_only=True)["Upload"].values
            payload = [dict(zip(header, row)) for row in records]
            keys = [tuple(r[f] for f in header[:4]) for r in payload]
            duplicates = Counter(keys)
            findings = {}
            for i, (row, key) in enumerate(zip(payload, keys), 2):
                codes = []
                if duplicates[key] > 1:
                    codes.append("DUPLICATE_KEY")
                for meta in fields:
                    f = meta["Field"]
                    v = row[f]
                    if v is None and meta["Required"] == "YES":
                        codes.append("MANDATORY_MISSING")
                    elif v is not None and v not in allowed[f]:
                        codes.append("INVALID_VALUE")
                    scoped = [r for r in rules if r["Target Field"] == f and r["Source Value"] == row[r["Source Field"]]]
                    if v is not None and scoped and v not in {r["Target Value"] for r in scoped}:
                        codes.append("INVALID_DEPENDENCY")
                if codes:
                    findings[i] = set(codes)
            return findings

        self.assertEqual(verify(CUSTOMER / "expected-generated.xlsx"), {})
        self.assertEqual(verify(CUSTOMER / "populated.xlsx"), {
            2: {"DUPLICATE_KEY"}, 3: {"INVALID_DEPENDENCY"}, 4: {"INVALID_DEPENDENCY"},
            5: {"MANDATORY_MISSING"}, 6: {"INVALID_VALUE"}, 7: {"DUPLICATE_KEY"},
        })

    def test_material_payload_expectations(self):
        _, data = self.material
        rules = data[8]
        allowed = {r["Field"]:r["Value"] for r in data[7]}
        header, *records = load_workbook(MATERIAL / "populated.xlsx", read_only=True)["Material"].values
        keys = Counter(r[0] for r in records)
        errors = {}
        for excel_row, raw in enumerate(records, 2):
            row = dict(zip(header, raw))
            parts = raw[0].split("-")
            issues = set()
            if keys[raw[0]] > 1:
                issues.add("DUPLICATE_KEY")
            if not re.fullmatch(rules[-1]["Regex"], raw[0]):
                issues.add("INVALID_LENGTH")
            for rule, part in zip(rules, parts):
                if rule["Source Type"] == "DERIVED":
                    source = rule["Source"].split(".")[1]
                    if part != row[source] or part != allowed[source]:
                        issues.add("INVALID_VALUE")
                elif not rule["Start"] <= int(part) <= rule["End"]:
                    issues.add("INVALID_RANGE")
            if issues:
                errors[excel_row] = issues
        self.assertEqual(errors, {2: {"DUPLICATE_KEY"}, 4: {"INVALID_LENGTH","INVALID_RANGE"}, 5: {"INVALID_VALUE"}, 6: {"DUPLICATE_KEY"}})

    def test_skill_references_are_standalone_and_synchronized(self):
        skills = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual(len(skills), 10)
        for skill in skills:
            self.assertIn("v0.3.0", skill.read_text())
            for reference in ["contract.md","requirements-template.md","validation.md","workbook-v030.json"]:
                self.assertEqual((skill.parent / "references" / reference).read_bytes(), (ROOT / "core" / reference).read_bytes())

if __name__ == "__main__":
    unittest.main()
