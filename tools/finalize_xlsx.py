"""Add section links and outlines, and make Excel lookup ranges absolute."""
import json
import sys
from pathlib import Path
from zipfile import ZipFile

from lxml import etree

MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"

def tag(name):
    return f"{{{MAIN}}}{name}"

def column(number):
    prefix, digit = divmod(number - 1, 26)
    return (column(prefix) if prefix else "") + chr(65 + digit)

def finalize(path):
    layout_path = Path(str(path) + ".layout.json")
    spec = json.loads(layout_path.read_text())
    temporary = path.with_suffix(".tmp")
    with ZipFile(path) as source, ZipFile(temporary, "w") as target:
        for entry in source.infolist():
            raw = source.read(entry)
            if entry.filename == "xl/workbook.xml":
                root = etree.fromstring(raw)
                for element in root.findall(f"{tag('definedNames')}/{tag('definedName')}"):
                    sheet, _, address = element.text.rpartition("!")
                    import re
                    element.text = sheet + "!" + re.sub(r"(?<!\$)([A-Z]+)(\d+)", r"$\1$\2", address)
                calc = root.find(tag("calcPr"))
                if calc is None:
                    calc = etree.SubElement(root, tag("calcPr"))
                calc.attrib.update({"calcMode": "auto", "fullCalcOnLoad": "1"})
                raw = etree.tostring(root)
            elif entry.filename.startswith("xl/worksheets/sheet") and entry.filename.endswith(".xml"):
                index = int(Path(entry.filename).stem.removeprefix("sheet"))
                root = etree.fromstring(raw)
                if index == 1:
                    columns = root.find(tag("cols"))
                    etree.SubElement(columns, tag("col"), min="27", max=str(spec["lookupCol"]), hidden="1")
                worksheet_properties = root.find(tag("sheetPr"))
                if worksheet_properties is None:
                    worksheet_properties = etree.Element(tag("sheetPr"))
                    root.insert(0, worksheet_properties)
                outline = worksheet_properties.find(tag("outlinePr"))
                if outline is None:
                    outline = etree.SubElement(worksheet_properties, tag("outlinePr"))
                outline.set("summaryBelow", "0")
                row_groups = [(start, end) for sheet, start, end in spec["groups"] if sheet == index]
                for row in root.find(tag("sheetData")).findall(tag("row")):
                    number = int(row.get("r"))
                    for start, end in row_groups:
                        if start <= number <= end:
                            row.set("hidden", "1")
                            row.set("outlineLevel", "1")
                            break
                        if number == start - 1:
                            row.set("collapsed", "1")
                format_properties = root.find(tag("sheetFormatPr"))
                if format_properties is not None and row_groups:
                    format_properties.set("outlineLevelRow", "1")
                links = etree.Element(tag("hyperlinks"))
                sheet_name = ["Proje ve Kapsam", "Organizasyon ve SPRO", "Alanlar ve Değerler",
                              "Kurallar ve Referanslar", "Hedef Eşleştirme"][index - 1]
                for sheet_number, cell, target_cell in spec["navigate"]:
                    if sheet_number == index:
                        etree.SubElement(links, tag("hyperlink"), ref=cell,
                                         location=f"'{sheet_name}'!{target_cell}")
                later_tags = set(map(tag, ["printOptions", "pageMargins", "pageSetup", "headerFooter",
                                           "rowBreaks", "colBreaks", "drawing", "legacyDrawing",
                                           "tableParts", "extLst"]))
                insertion = next((i for i, child in enumerate(root) if child.tag in later_tags), len(root))
                root.insert(insertion, links)
                raw = etree.tostring(root)
            target.writestr(entry, raw)
    temporary.replace(path)
    layout_path.unlink()
    Path(str(path) + ".inspect.ndjson").unlink(missing_ok=True)

for file in sys.argv[1:]:
    finalize(Path(file))
