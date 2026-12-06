"""Verify layout, dropdown offsets, and compatibility of the five-tab release."""
from collections import Counter
from copy import deepcopy
import json
import tempfile
import unittest
from pathlib import Path

from openpyxl import load_workbook

from read_requirements import ROOT, LAYOUT, SCHEMA, read, check

TEMPLATE = ROOT / "templates/requirements-template.xlsx"
VERSION = LAYOUT["version"]


class CompactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.book = load_workbook(TEMPLATE)

    def test_five_tabs_and_navigation(self):
        self.assertEqual(self.book.sheetnames, [row[0] for row in LAYOUT["tabs"]])
        for sheet, (_, _, sections) in zip(self.book, LAYOUT["tabs"]):
            self.assertEqual(sheet.freeze_panes, "A5")
            for offset, index in enumerate(sections, 1):
                head = LAYOUT["sections"][str(index)]["row"]
                self.assertTrue(sheet.cell(4, offset).hyperlink.location.endswith(f"!A{head}"))
                self.assertFalse(sheet.row_dimensions[head].hidden)
                if index > 2:
                    self.assertTrue(sheet.row_dimensions[head + 30].hidden)
                    self.assertEqual(sheet.row_dimensions[head + 30].outlineLevel, 1)

    def test_blank_still_has_full_catalogue(self):
        version, tables = read(TEMPLATE)
        self.assertEqual(version, VERSION)
        self.assertFalse(check(version, tables))
        self.assertEqual(len(tables[3]), len(SCHEMA["views"]))
        self.assertEqual(len(tables[6]), len(SCHEMA["fields"]))
        self.assertFalse(any(r.get("Selected") for r in tables[3]))
        self.assertFalse(tables[5])

    def test_dropdown_formulas_reference_their_own_sections(self):
        for name, target, expected in [
            ("Proje ve Kapsam", "C35", ("$A35", "$B35")),
            ("Alanlar ve Değerler", "C1008", ("$A1008", "$B1008")),
            ("Kurallar ve Referanslar", "B1008", ("$A1008",)),
            ("Hedef Eşleştirme", "C8", ("$A8", "$B8")),
        ]:
            rule = next(d for d in self.book[name].data_validations.dataValidation if target in d)
            self.assertFalse(rule.showDropDown)
            self.assertTrue(all(reference in rule.formula1 for reference in expected), rule.formula1)

    def test_examples_preserve_canonical_structure(self):
        for fixture in ["customer-sales-area", "material-numbering"]:
            directory = ROOT / "examples" / fixture
            version, current = read(directory / "requirements-v031.xlsx")
            earlier, previous = read(directory / "requirements-v030.xlsx")
            self.assertEqual((version, earlier), (VERSION, "0.3.0"))
            self.assertEqual(check(version, current), [])
            for index in range(2, 13):
                def rules(rows):
                    return Counter(json.dumps({k: v for k, v in r.items() if k != "_row"}, sort_keys=True) for r in rows)
                self.assertEqual(rules(current[index]), rules(previous[index]), (fixture, index))

    def test_assignment_on_one_row_and_leading_zeros(self):
        path = ROOT / "examples/customer-sales-area/requirements-v031.xlsx"
        worksheet = load_workbook(path)["Organizasyon ve SPRO"]
        self.assertEqual([worksheet.cell(1008, c).value for c in (4, 5, 6, 7)], ["1000", "10", "00", None])
        self.assertEqual(worksheet["F1008"].number_format, "@")
        self.assertIn("dv_assignment_components", worksheet["C1008"].value)
        version, data = read(path)
        dom = [item for item in data[5] if item["Tuple ID"] == "DOM"]
        self.assertEqual({row["_row"] for row in dom}, {1008})
        self.assertEqual({row["Org Field"] for row in dom}, {"VKORG", "VTWEG", "SPART"})
        changed = deepcopy(data)
        del changed[5][0]
        issues = check(version, changed)
        self.assertTrue(any(i["code"] == "INVALID_ASSIGNMENT_COMPONENTS" and
                            i["sheet"] == "Organizasyon ve SPRO" and i["row"] == 1008 for i in issues))
        duplicate = deepcopy(changed)
        duplicate[5].append({**data[5][0], "_row": 1020})
        self.assertTrue(any(i["code"] == "DUPLICATE_ASSIGNMENT_ID" for i in check(version, duplicate)))

    def test_pasted_extra_component_is_reported(self):
        book = load_workbook(ROOT / "examples/customer-sales-area/requirements-v031.xlsx")
        book["Organizasyon ve SPRO"]["G1008"] = "0123"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.xlsx"
            book.save(path)
            self.assertTrue(any(i["code"] == "INVALID_ASSIGNMENT_COMPONENTS" for i in check(*read(path))))

if __name__ == "__main__":
    unittest.main()
