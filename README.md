# SAP Master Data Skills v0.3.2

SAP ECC ve S/4HANA için Excel tabanlı ana veri üretimi, doğrulama, genişletme, düzeltme ve kalite analizi. 10 Agent Skill, proje kurallarını ve hedef yükleme şablonunu ayrı dosyalardan okur. SAP erişimi, yükleme ve sistem kabulü ana veri ekibine aittir.

## Önerilen dolu şablonlar

| Senaryo | Gereksinim şablonu |
|---|---|
| 100 müşteri, Genel Bilgiler 1 ve 2 ile SD | [Dolu müşteri şablonu](examples/customer-general-sd/requirements-v031.xlsx) |
| Müşteri satış alanı | [Dolu satış alanı şablonu](examples/customer-sales-area/requirements-v031.xlsx) |
| Haricî malzeme numarası | [Dolu malzeme şablonu](examples/material-numbering/requirements-v031.xlsx) |

Gereksinim dosyası verilmediğinde ajan önce ilgili dolu örneği önerir. Kullanıcı örnekle ilerlemeyi seçtiğinde veya proje kurallarını verdiğinde ana veri Excel’i ayrı üretilir. Boş başlamak için [boş gereksinim şablonunu](templates/requirements-template.xlsx) kullanın. Paket sürümü v0.3.2, Excel sözleşmesi v0.3.1'dir.

## Başlangıç

1. `templates/requirements-template.xlsx` dosyasının proje kopyasını açın. Beş sekmenin üstündeki bölüm bağlantılarını kullanın. Ek aday ve giriş satırları soldaki + işaretiyle açılır. Açık mavi hücrelere giriş yapın. Gri sütunlar aday tablo, kayıt anahtarı veya teknik alan üretir.
2. **Proje ve Kapsam** bölümünde SAP sürümünü, işlemi, ana veri nesnesini ve görünümleri seçin. **Organizasyon ve SPRO** sekmesinde kodları metin olarak tanımlayın. Tayin başına tek kombinasyon satırı açın ve Kod 1–4 alanlarını gösterilen sırada doldurun.
3. **Alanlar ve Değerler** sekmesinde SAP alan seçim statülerini ve izinli değerleri teyit edin. **Kurallar ve Referanslar** sekmesinde ilgili kural bölümlerini kullanın. **Hedef Eşleştirme** sekmesinde ayrı yükleme dosyasının başlıklarını belirtin. Üst seçim değiştiğinde alt hücreleri yeniden kontrol edin.
4. Dosya okuyabilen bir ajana `AGENTS.md` ve ilgili skill ile birlikte proje kopyasını, varsa hedef Excel şablonunu ve kaynak veriyi verin. Skill destekleyen istemcilerde ilgili klasörü tüm `references/` ve varsa `assets/` içeriğiyle birlikte kurun.

Örnek istek: “`examples/customer-sales-area/populated.xlsx` dosyasını aynı klasördeki `requirements-v031.xlsx` kurallarıyla doğrula. Kaynak hücreleri değiştirme ve bulguları satır bazında raporla.”

## Çalışma modları

| Mod | İş |
|---|---|
| TEMPLATE / VIEW_SELECTION | Gereksinim şablonu ve SAP görünüm kapsamı |
| GENERATE / VALIDATE | Test verisi üretimi veya mevcut verinin kontrolü |
| COMPLETE / CORRECT | Onaylı kurallarla tamamlama veya düzeltme |
| EXTEND | Mevcut anahtarları koruyarak yeni organizasyon seviyelerine genişletme |
| COMPARE / PROFILE | Veri karşılaştırma ve kalite profili |
| CROSS_MODULE_VALIDATION | Modüller ve organizasyon kayıtları arası kontroller |

Mevcut iki sekmeli `templates/input-template.xlsx` ve v0.2 / v0.3.0 12 sekmeli dosyalar desteklenir. Yeni düzenin bölüm konumları `core/layout-v031.json` dosyasındadır. Teknik veri anahtarları sürümler arasında ortaktır. `core/requirements-template.md` sekme davranışlarını, `core/workbook-v030.json` başlık ve alan eşleştirmelerini tanımlar. Aday SAP kataloğu ve örnek IMG yolları proje sistemine göre teyit edilir. Örnek kodlar sentetiktir.

## Çevrimdışı kontroller

Python 3.10+ ve `openpyxl` ile:

```sh
python tools/read_requirements.py examples/customer-sales-area/requirements-v031.xlsx
python tools/test_release.py
python tools/test_compact.py
```

Okuyucu biçim, alan ve tayin kontrolleri yapar. Kayıt düzeyindeki süreçler, mevcut Agent Skill iş akışları içinde yürütülür. `READY_FOR_HANDOVER` çevrimdışı kontrollerin kapsamıyla sınırlıdır. Test kapsamı ve Excel istemcisinde uygulanacak senaryolar `evaluations/v031.md` dosyasındadır. Eski kabul senaryoları `evaluations/v02.md` dosyasında durur.

## Örnekler

- `examples/customer-sales-area/` dosyalarında v0.3.1 kuralları, eski iki sekmeli kurallar, hedef şablon, hatalı kayıtlar ve beklenen üretim çıktısı bulunur.
- `examples/material-numbering/` dosyalarında üç segmentli haricî malzeme numarası için v0.3.1 kuralları ve olumlu/olumsuz test kayıtları bulunur.

## Şablonu derleme

`tools/build-workbooks.mjs` dosyasını Artifact Tool kurulu Node çalışma dizinine kopyalayın ve `node build-workbooks.mjs REPO_ABSOLUTE_PATH OUTPUT_DIRECTORY` ile çalıştırın. Derleyici katalog ve örnek JSON dosyalarını okur. Ardından `python tools/finalize_xlsx.py OUTPUT_DIRECTORY/SAP_Master_Data_Requirements_v0.3.1.xlsx examples/*/requirements-v031.xlsx` ile bölüm bağlantılarını, satır gruplarını ve adlandırılmış aralıkları son haline getirin. Bu adım için `lxml` gerekir. Çıktıyı `templates/requirements-template.xlsx` dosyasına kopyalayıp testleri çalıştırın.
