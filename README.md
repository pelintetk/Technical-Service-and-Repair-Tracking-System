
# Teknik Servis ve Onarım Takip Sistemi (TSRTS)

## 1. Proje Bilgileri

- Ders: SE342 – Yazılım Testi ve Doğrulama
- Öğrenci: Pelin Tetik
- Tarih: 09.12.2026
- Proje türü: Bireysel vize projesi

## 2. Projenin Amacı

Bu proje, arızalı cihazların teknik servis süreçlerinin
servis talebinin oluşturulmasından cihazın müşteriye
teslim edilmesine kadar takip edilmesini amaçlamaktadır.

Sistemin temel iş kuralı, müşteri fiyat teklifini
onaylamadan onarım işleminin başlatılamamasıdır.

## 3. Sistem Aktörleri

- Müşteri: Servis talebi oluşturur, fiyat teklifini
  kabul veya reddeder.
- Servis görevlisi: Teknisyen atar, raporları görüntüler
  ve cihaz teslimini kaydeder.
- Teknisyen: Cihazı inceler, fiyat teklifi hazırlar
  ve onaylanan onarımları gerçekleştirir.

## 4. Proje Kapsamı

- Gereksinim analizi
- Jira ile proje ve sprint yönetimi
- Use Case ve Sequence diyagramları
- İlişkisel veritabanı tasarımı ve ERD
- SQL tabloları, kısıtları ve trigger'lar
- Örnek veri oluşturulması
- SQL raporlama sorguları
- Statik inceleme ve doküman iyileştirme

Web veya mobil uygulama geliştirme ve dinamik
uygulama testleri vize projesinin kapsamı dışındadır.

## 5. Kullanılan Teknolojiler

| Teknoloji | Kullanım amacı |
|---|---|
| SQLite | İlişkisel veritabanı |
| SQL | Veri tanımlama ve sorgulama |
| DBeaver | Veritabanı yönetimi ve ERD |
| Python sqlite3 | SQL dosyalarının çalıştırılması |
| Visual Studio Code | Kod geliştirme |
| Jira | Proje ve görev yönetimi |
| Git ve GitHub | Sürüm kontrolü |

## 6. Veritabanı Tasarımı

Veritabanı beş tablo ve dört yabancı anahtar
ilişkisinden oluşmaktadır.

- customers: Müşteri bilgileri
- service_officers: Servis görevlileri
- technicians: Teknisyen bilgileri
- service_requests: Servis talepleri
- quotations: Fiyat teklifleri

Veri bütünlüğünü ve temel iş kurallarını desteklemek
amacıyla PRIMARY KEY, FOREIGN KEY, NOT NULL,
UNIQUE, CHECK kısıtları ve 12 trigger kullanılmıştır.

## 7. Temel İş Kuralları

- BR-01: Her servis talebi mevcut bir müşteriye aittir.
- BR-02: Teknisyen atama yetkisi servis görevlisine aittir.
- BR-03: Fiyat teklifi, cihaz incelemesinden sonra
  atanmış teknisyen tarafından hazırlanır.
- BR-04: Müşteri onayı olmadan onarım başlatılamaz.
- BR-05: Teklifin reddedilmesi talebi onarım yapılmadan kapatır.
- BR-06: Başarılı onarım sürecinde cihaz teslimi,
  onarım tamamlandıktan sonra gerçekleştirilir.

Rol bazlı işlem yetkilerinin uygulama seviyesinde
doğrulanması final aşamasına bırakılmıştır.

## 8. Servis Talebi Yaşam Döngüsü

Ortak süreç:

CREATED → ASSIGNED → INSPECTED → AWAITING_APPROVAL

Teklif kabul edilirse:

APPROVED → IN_REPAIR → REPAIRED → DELIVERED

Teklif reddedilirse:

CLOSED_REJECTED

### Açık Servis Talebi Tanımı

Aşağıdaki durumlar açık servis talebi olarak kabul edilir:

- CREATED
- ASSIGNED
- INSPECTED
- AWAITING_APPROVAL
- APPROVED
- IN_REPAIR
- REPAIRED

DELIVERED ve CLOSED_REJECTED kapalı durumlardır.

## 9. Kurulum ve SQL Dosyalarının Çalıştırılması

### Projeyi indirme

```bash
git clone https://github.com/pelintetk/Technical-Service-and-Repair-Tracking-System.git
cd Technical-Service-and-Repair-Tracking-System
```

Python 3 kurulumu gereklidir. sqlite3 ve pathlib
Python standart kütüphanesinde bulunmaktadır.

### SQL çalıştırma sırası

1. database/schema.sql
2. database/seed.sql
3. database/queries.sql

### Veritabanı şemasının oluşturulması

Aşağıdaki komut yeni ve boş bir veritabanında çalıştırılır.

```bash
python -c "import sqlite3; from pathlib import Path; c=sqlite3.connect('database/tsrts.db'); c.executescript(Path('database/schema.sql').read_text(encoding='utf-8')); c.close()"
```

### Örnek verilerin eklenmesi

```bash
python -c "import sqlite3; from pathlib import Path; c=sqlite3.connect('database/tsrts.db'); c.executescript(Path('database/seed.sql').read_text(encoding='utf-8')); c.close()"
```

Kurulum ve örnek veri komutları aynı veritabanında
tekrar çalıştırılmamalıdır.

### DBeaver bağlantısı

DBeaver üzerinden SQLite bağlantısı oluşturulur ve
database/tsrts.db dosyası seçilir.

queries.sql dosyasındaki iki sorgu ayrı ayrı çalıştırılır.

SQLite yabancı anahtar kontrolleri bağlantı bazında
etkinleştirilmelidir:

```sql
PRAGMA foreign_keys = ON;
```

Trigger içeren SQL dosyalarının çalıştırılmasında
DBeaver komut ayırma problemi yaşandığından
Python executescript yöntemi tercih edilmiştir.

## 10. SQL Sorguları ve Sonuçları

### Sorgu 1: Teknisyenin Açık Servis Talepleri

Teknisyen ID değeri 1 olan Ahmet Yildiz'a atanmış
açık servis talepleri listelenmiştir.

Beklenen kayıt sayısı: 3
Gerçek kayıt sayısı: 3

| Talep ID | Cihaz | Durum |
|---|---|---|
| 1 | Laptop | IN_REPAIR |
| 2 | Smartphone | AWAITING_APPROVAL |
| 5 | Printer | ASSIGNED |

### Sorgu 2: Müşteri Kararı Bekleyen Teklifler

Beklenen kayıt sayısı: 2
Gerçek kayıt sayısı: 2

| Teklif ID | Cihaz | Tutar | Karar |
|---|---|---:|---|
| 2 | Smartphone | 2200 | PENDING |
| 5 | Television | 1500 | PENDING |

Her iki sorgunun gerçek sonuçları beklenen
örnek veri sonuçlarıyla eşleşmiştir.

## 11. Veritabanı Doğrulaması

SQL şeması ve örnek veriler boş bir geçici
veritabanında başarıyla çalıştırılmıştır.

- Oluşturulan tablo sayısı: 5
- Oluşturulan trigger sayısı: 12
- Integrity Check: OK
- Foreign Key Violations: 0
- SQL raporlama sorguları: Başarılı

Bu sonuçlar bütün negatif senaryoların,
performans ve güvenlik gereksinimlerinin
doğrulandığı anlamına gelmemektedir.

## 12. Statik Test ve İnceleme

ISTQB ve IEEE rehberleri doğrultusunda dört
statik inceleme yöntemi değerlendirilmiştir:

1. Gayriresmî İnceleme (Informal Review)
2. Adım Adım İnceleme (Walkthrough)
3. Teknik İnceleme (Technical Review)
4. Resmî İnceleme (Inspection)

Proje kapsamında kontrol listesi temelli
gayriresmî inceleme yöntemi uygulanmıştır.

Gereksinim Analizi v1.0 üzerinde dört bulgu
tespit edilmiştir:

- DEF-01: Zorunlu cihaz bilgilerinin belirsizliği
- DEF-02: Onarım tamamlama ön koşulunun eksikliği
- DEF-03: Raporlama yetkisinin belirsizliği
- DEF-04: Performans ölçüm koşullarının eksikliği

Düzeltmeler Gereksinim Analizi v1.1 sürümünde
doküman seviyesinde uygulanmıştır.

İnceleme, resmî standart uygunluk denetimi değildir.

## 13. Proje Yönetimi

Proje Jira üzerinden beş sprint halinde yönetilmiştir.

| Sprint | İçerik | Planlanan süre |
|---|---|---:|
| Sprint 1 | Gereksinim analizi ve planlama | 45 dk |
| Sprint 2 | Sistem tasarımı | 45 dk |
| Sprint 3 | Veritabanı uygulaması | 40 dk |
| Sprint 4 | Statik test ve inceleme | 30 dk |
| Sprint 5 | Dokümantasyon ve teslim | 35 dk |

Toplam planlanan süre: 195 dakika.

Jira proje anahtarı: TSRTS

Jira bağlantısı: (https://st-team-w418v5nf.atlassian.net/jira/software/projects/TSRTS/boards/35/backlog?atlOrigin=eyJpIjoiZjZkOWQwNDRhMzQ4NDc3NmFlNWExOGUzOTFiODMyZGIiLCJwIjoiaiJ9)

## 14. Proje Dosya Yapısı

```text
Technical-Service-and-Repair-Tracking-System/
├── database/
│   ├── schema.sql
│   ├── seed.sql
│   └── queries.sql
├── diagrams/
│   ├── Use Case Diagram
│   ├── Sequence Diagram
│   └── TSRTS_ERD.png
├── docs/
│   ├── TSRTS_Gereksinim_Analizi_v1.0_TR.docx
│   ├── TSRTS_Statik_Inceleme_Raporu_TR.docx
│   └── TSRTS_Gereksinim_Analizi_v1.1_TR.docx
├── evidence/
├── presentation/
├── .gitignore
└── README.md
```

## 15. Bireysel Katkı Beyanı

Proje Pelin Tetik tarafından bireysel olarak
yürütülmüştür. Gereksinim analizi, Jira yönetimi,
sistem modelleme, veritabanı uygulaması,
statik inceleme ve teslim hazırlıkları proje
kapsamında gerçekleştirilmiştir.

## 16. Yapay Zekâ Kullanımı ve Doğrulama

Proje geliştirme sürecinde ChatGPT'den gereksinim
taslağı, SQL kodu, teknik açıklamalar, statik
inceleme ve dokümantasyon konularında destek alınmıştır.

SQL dosyaları Python ve SQLite ile çalıştırılmış,
veritabanı yapısı DBeaver üzerinden incelenmiş
ve sorgu sonuçları beklenen çıktılarla
karşılaştırılmıştır.

Yapay zekâ tarafından önerilen içeriklerin
doğruluğu yalnızca gerçekleştirilen kontroller
kapsamında değerlendirilmiştir.
