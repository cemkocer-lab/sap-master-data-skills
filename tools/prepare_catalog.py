"""Read the legacy requirements catalog and build the v0.3.0 workbook specification."""
import json
import sys
from pathlib import Path

from openpyxl import load_workbook

source = load_workbook(sys.argv[1], read_only=True)
root = Path(__file__).resolve().parents[1]
directory = root / "core"

def rows(sheet):
    return [r for r in list(source.worksheets[sheet - 1].values)[1:] if r[0]]

labels = dict(line.split("=", 1) for line in (directory / "field-labels-tr.txt").read_text().splitlines())
views = rows(3)
fields = rows(6)
view_labels = [
    [r[0], r[2], label]
    for r, label in zip(views, (directory / "view-labels-tr.txt").read_text().splitlines(), strict=True)
]
assert {r[3] for r in fields} <= labels.keys()
org = dict(line.split("=", 1) for line in (directory / "org-labels-tr.txt").read_text().splitlines())
assignments = [
    ("SALES_AREA", "Satış alanı oluştur", "SD / Set Up Sales Area", "VKORG VTWEG SPART"),
    ("SALES_ORG_COMPANY", "Satış organizasyonu → şirket kodu", "SD / Assign Sales Organization to Company Code", "VKORG BUKRS"),
    ("SALES_PLANT", "Satış org. / kanal → üretim yeri", "SD / Assign Sales Organization – Distribution Channel – Plant", "VKORG VTWEG WERKS"),
    ("PLANT_STORAGE", "Üretim yeri → depo yeri", "Definition / MM / Maintain Storage Location", "WERKS LGORT"),
    ("PLANT_VALUATION", "Üretim yeri → değerleme alanı", "Definition / Logistics – General / Define Valuation Level", "WERKS BWKEY"),
    ("VALUATION_COMPANY", "Değerleme alanı → şirket kodu", "Logistics – General / Valuation Level and Plant Company Code (derived)", "BWKEY BUKRS"),
    ("PURCHASING_PLANT", "Satınalma organizasyonu → üretim yeri", "MM / Assign Purchasing Organization to Plant", "EKORG WERKS"),
    ("SALES_AREA_OFFICE", "Satış alanı → satış bürosu", "SD / Assign Sales Office to Sales Area", "VKORG VTWEG SPART VKBUR"),
    ("SALES_OFFICE_GROUP", "Satış bürosu → satış grubu", "SD / Assign Sales Group to Sales Office", "VKBUR VKGRP"),
    ("PLANT_COMPANY", "Üretim yeri → şirket kodu", "Logistics – General / Assign Plant to Company Code", "WERKS BUKRS"),
    ("PURCHASING_COMPANY", "Satınalma organizasyonu → şirket kodu", "MM / Assign Purchasing Organization to Company Code", "EKORG BUKRS"),
]
titles = [
    ("Proje ve SAP sistem kapsamı", "SAP sürümünü, işlem modunu ve kullanılacak ayrı hedef şablonu belirtin.", "Proje parametresi|Proje değeri|Giriş açıklaması"),
    ("Ana veri nesnesi ve işlem kapsamı", "Müşteri / BP ve malzeme ana verisi için işlemi, adedi ve numara tayinini belirleyin.", "Ana veri nesnesi|Kapsamda mı?|Ana veri işlemi|Kayıt adedi|Numara tayini|Danışman notu"),
    ("SAP görünümleri ve kayıt anahtarları", "Nesne → modül → görünüm sırasıyla seçin. Aday tabloları ve kayıt anahtarlarını hedef sistemde doğrulayın.", "Ana veri nesnesi|SAP modülü|SAP görünümü|Aday SAP tabloları|Aday kayıt anahtarı|Kapsamda mı?|Görünüm zorunluluğu|Sorumlu danışman"),
    ("Organizasyon birimleri ve kodları", "Organizasyon birimini adıyla seçin. Kodları metin olarak girin. Örn. bölüm kodu 00.", "Ana veri nesnesi|Organizasyon birimi|Organizasyon kodu|Organizasyon tanımı|SAP teknik alanı"),
    ("SPRO organizasyon tayinleri", "Tayin türünü seçin. Bir kombinasyonun bileşenlerini aynı tayin türü ve kombinasyon kimliği altında, istediğiniz sırada girin.", "SPRO tayin türü|Kombinasyon kimliği|Organizasyon bileşeni|Tayin edilen kod|SAP teknik alanı|IMG aktivitesi / türetim|Tayin onayı|Kontrol kanıtı"),
    ("Alan kataloğu ve alan seçim statüsü", "Aday alanları teyit edin. Alan seçim statüsünü hedef işlem ve uyarlamadan doğrulayıp girin.", "Ana veri nesnesi|SAP görünümü|SAP tablosu|SAP ekran alanı|Alan açıklaması|Veri zorunluluğu|Veri tipi|Alan uzunluğu|Anahtar mı?|Alan kuralı|Sabit değer|Alan teyitli mi?|SAP teknik alanı|Alan seçim statüsü|Alan seçimi bağlamı"),
    ("İzinli alan değerleri", "Nesne → tablo → alan seçin. Koşullu değer izinlerini 09 numaralı sekmede tanımlayın.", "Ana veri nesnesi|SAP tablosu|SAP ekran alanı|İzinli değer|Değer açıklaması|Değer grubu|SAP teknik alanı"),
    ("Numara tayini ve kod segmentleri", "Kural kimliği ve segment sırası ile haricî numara biçimini tanımlayın. İç numaralar SAP tarafından tayin edilir.", "Ana veri nesnesi|Teknik kimlik alanı|Numara kuralı kimliği|Segment sırası|Segment uzunluğu|Karakter sınıfı|Segment kaynak türü|Kaynak değer veya alan|Segment ayıracı|Başlangıç|Bitiş|Artış|Dolgu karakteri|Sayaç sıfırlama kapsamı|Rezerve değerler|Düzenli ifade|Tekillik kapsamı"),
    ("SAP alan bağımlılıkları", "Aynı koşul grubu VE, farklı gruplar VEYA çalışır. Tablolar arasında birleştirme anahtarını belirtin.", "Bağımlılık kimliği|Ana veri nesnesi|Hedef SAP tablosu|Hedef ekran alanı|Hedef değer|Koşul grubu|Kaynak SAP tablosu|Kaynak ekran alanı|Karşılaştırma işleci|Koşul değeri|Kural aksiyonu|Birleştirme anahtarları|Hedef teknik alan|Kaynak teknik alan"),
    ("Test verisi üretim parametreleri", "Sentetik veri üretim stratejisini ve tekrar üretilebilirlik için seed değerini tanımlayın.", "Ana veri nesnesi|Teknik alan / TABLO.ALAN|Üretim stratejisi|Strateji parametresi|Parametre değeri|Seed"),
    ("Referans ana veri kayıtları", "Aynı referans kümesi ve kayıt kimliği altında kayıt alanlarını ayrı satırlara girin.", "Ana veri nesnesi|Referans veri kümesi|Referans kayıt kimliği|Referans alanı|Referans alan değeri"),
    ("Hedef yükleme şablonu eşleştirmesi", "Kaynak tablo ve ekran alanını seçin. Hedef başlığı ve satır numaralarını ayrı yükleme dosyasından alın.", "Ana veri nesnesi|Kaynak SAP tablosu|Kaynak ekran alanı|Hedef Excel sekmesi|Hedef sütun başlığı|Başlık satırı|İlk veri satırı|Dönüşüm kuralı|Kaynak teknik alan"),
]
spec = {
    "version": "0.3.0",
    "header_row": 4,
    "first_data_row": 5,
    "last_validated_row": 1000,
    "sheets": [
        dict(name=sheet.title, title=title, guidance=guide, labels=headers.split("|"),
             keys=list(next(sheet.values))[:4] if i == 4 else
             (list(next(sheet.values))[:4] if i == 3 else list(next(sheet.values))))
        for i, (sheet, (title, guide, headers)) in enumerate(zip(source.worksheets, titles, strict=True))
    ],
    "extra_keys": {
        "04": ["Org Technical Field"], "05": ["Org Technical Field", "IMG Activity", "Assignment Confirmed", "Evidence"],
        "06": ["Technical Field", "Field Selection Status", "Field Selection Context"],
        "07": ["Technical Field"], "09": ["Target Technical Field", "Source Technical Field"], "12": ["Source Technical Field"],
    },
    "field_labels": labels,
    "org_labels": org,
    "assignments": assignments,
    "views": views,
    "view_labels": view_labels,
    "fields": fields,
}
for index, sheet in enumerate(spec["sheets"], 1):
    sheet["keys"] += spec["extra_keys"].get(f"{index:02}", [])
    assert len(sheet["labels"]) == len(sheet["keys"]), sheet
del spec["extra_keys"]
(directory / "workbook-v030.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n")
