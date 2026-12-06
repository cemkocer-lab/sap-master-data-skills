"""Create the synthetic v0.3 requirement inputs from the checked-in fixtures."""
import json
from pathlib import Path

from openpyxl import load_workbook

root = Path(__file__).resolve().parents[1]
examples = root / "examples"

def save(scenario, data):
    path = examples / scenario / "requirements-v030.json"
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")

w = load_workbook(examples / "customer-sales-area" / "rules.xlsx", read_only=True)
required = list(w["Field Definitions"].values)[1:]
values = list(w["Field Values"].values)[1:]
customer = {
    "project": {"Project": "Synthetic SD sales area", "SAP Release": "S/4HANA 2023",
                "Purpose": "Offline fixture", "Mode": "GENERATE", "Output Language": "EN",
                "Target Template": "target-template.xlsx"},
    2: [["CUSTOMER", "YES", "GENERATE", 4, "EXTERNAL", "Synthetic fixture"]],
    3: [["CUSTOMER", "SD", "Sales", None, None, "YES", "YES"]],
    4: [["CUSTOMER", field, value, text] for field, value, text in [
        ("VKORG", "1000", "Domestic"), ("VKORG", "2000", "Export"),
        ("VTWEG", "10", "Domestic"), ("VTWEG", "20", "Export"), ("SPART", "00", "Common"),
    ]],
    5: [["SALES_AREA", tuple_id, field, value, None, None, "YES", "Synthetic fixture"]
        for tuple_id, org, channel in [("DOM", "1000", "10"), ("EXP", "2000", "20")]
        for field, value in [("VKORG", org), ("VTWEG", channel), ("SPART", "00")]],
    6: [["CUSTOMER", "Sales", "KNVV", field, None, mandatory, kind, length, key, rule,
         fixed, "YES", None, "REQUIRED", "Synthetic create/sales area"]
        for field, _, mandatory, kind, length, key, rule, fixed in required],
    7: [["CUSTOMER", "KNVV", field, value, description, group]
        for field, value, description, dep, expected, group in values],
    9: [[f"ALLOW_{field}", "CUSTOMER", "KNVV", field, value, f"CASE_{n}", "KNVV", dep,
         "EQ", expected, "ALLOW"] for n, (field, value, _, dep, expected, _) in enumerate(values, 1) if dep],
    10: [["CUSTOMER", "KNVV.KUNNR", "ALLOWED", None, None, 42]],
    12: [["CUSTOMER", "KNVV", field, "Upload", field, 1, 2]
         for field, *_ in required],
}
save("customer-sales-area", customer)
save("material-numbering", {
    "project": {"Project": "Synthetic material numbering", "SAP Release": "S/4HANA 2023",
                "Purpose": "Offline validation", "Mode": "VALIDATE", "Output Language": "EN"},
    2: [["MATERIAL", "YES", "VALIDATE", None, "EXTERNAL"]],
    3: [["MATERIAL", "GENERAL", "Basic Data 1", None, None, "YES", "YES"]],
    6: [["MATERIAL", "Basic Data 1", "MARA", field, None, "YES", "CHAR",
         length, "YES" if field == "MATNR" else "NO", None, None, "YES", None,
         "REQUIRED", "Synthetic create/basic data"]
        for field, length in [("MATNR", 11), ("MATKL", 3), ("FAMILY", 3)]],
    7: [["MATERIAL", "MARA", "FAMILY", "153"], ["MATERIAL", "MARA", "MATKL", "210"]],
    8: [
        ["MATERIAL", "MATNR", "MAT_TEST", 1, 3, "DIGITS", "DERIVED", "MARA.FAMILY", "-"],
        ["MATERIAL", "MATNR", "MAT_TEST", 2, 3, "DIGITS", "DERIVED", "MARA.MATKL", "-"],
        ["MATERIAL", "MATNR", "MAT_TEST", 3, 3, "DIGITS", "SEQUENTIAL", None, None,
         320, 999, 1, "0", "MARA.FAMILY,MARA.MATKL", None, "^[0-9]{3}-[0-9]{3}-[0-9]{3}$", "MARA.MATNR"],
    ],
    12: [["MATERIAL", "MARA", field, "Material", field, 1, 2] for field in ["MATNR", "FAMILY", "MATKL"]],
})
