# Teknik Servis ve Onarım Takip Sistemi (TSRTS)

## 1. Proje Bilgileri

- **Ders:** SE342 – Software Validation and Testing
- **Öğrenci:** Pelin Tetik
- **Proje türü:** Bireysel vize ve final projesi
- **Vize tarihi:** 09.12.2026
- **Final tarihi:** 29.12.2026
- **GitHub:** https://github.com/pelintetk/Technical-Service-and-Repair-Tracking-System
- **Final branch:** final-development

## 2. Projenin Amacı

Teknik servis süreçlerinin servis talebi oluşturulmasından cihazın müşteriye teslim edilmesine kadar dijital ortamda yönetilmesi amaçlanmaktadır.

Sistemin temel iş kuralı, müşteri fiyat teklifini onaylamadan onarım işleminin başlatılamamasıdır.

Final aşamasında vize projesinde hazırlanan gereksinimler, UML diyagramları ve ilişkisel veritabanı kullanılarak çalışan bir Django web uygulaması geliştirilmiştir.

## 3. Sistem Aktörleri

- **Müşteri:** Servis talebi oluşturur, fiyat teklifini kabul veya reddeder.
- **Servis görevlisi:** Teknisyen atar, raporları ve gecikmiş teklif uyarılarını görüntüler, cihaz teslimini kaydeder.
- **Teknisyen:** Cihazı inceler, fiyat teklifi hazırlar ve onaylanan onarımları gerçekleştirir.

## 4. Fonksiyonel Gereksinimler

| ID | Gereksinim |
|---|---|
| FR01 | Servis talebi oluşturma |
| FR02 | Teknisyen atama |
| FR03 | Cihaz inceleme |
| FR04 | Fiyat teklifi oluşturma |
| FR05 | Teklif kabul ve ret işlemleri |
| FR06 | Onarım başlatma |
| FR07 | Onarım tamamlama ve cihaz teslimi |
| FR08 | Servis talepleri ve teklif raporları |
| FR09 | Gecikmiş teklif uyarılarının görüntülenmesi |
| FR10 | Uyarıların güncel verilere göre yeniden değerlendirilmesi |

FR01–FR08 vize aşamasında tanımlanmış, final aşamasında uygulamaya aktarılmıştır. FR09 ve FR10 final kapsamında eklenmiştir.

## 5. Yeni Modül: Kurallı Teklif Uyarı Sistemi

Müşteri kararı bekleyen ve oluşturulmasının üzerinden en az 48 saat geçmiş teklifler servis görevlisine uyarı olarak gösterilir.

Modülün çalışma koşulları:

- Teklif kararı PENDING olmalıdır.
- Servis talebi AWAITING_APPROVAL durumunda olmalıdır.
- Teklifin yaşı en az 48 saat olmalıdır.
- Uyarı ekranına yalnızca servis görevlisi erişebilir.
- Ekran açıldığında veya yenilendiğinde koşullar yeniden değerlendirilir.
- Kabul veya ret işlemi sonrasında ilgili uyarı kaldırılır.
- Gecikmiş teklif bulunmadığında bilgilendirme mesajı gösterilir.

Mevcut veritabanındaki alanlar yeterli olduğundan yeni tablo oluşturulmamıştır. UML diyagramları ve gereksinim dokümanı güncellenmiştir.

## 6. Kullanılan Teknolojiler

| Teknoloji | Kullanım amacı |
|---|---|
| Python 3.14 | Backend geliştirme |
| Django 6.0.7 | Web uygulaması |
| HTML ve Bootstrap | Kullanıcı arayüzü |
| SQLite | İlişkisel veritabanı |
| SQL | Veri tanımlama ve sorgulama |
| Django Test Client | Dinamik uygulama testleri |
| DBeaver | Veritabanı yönetimi |
| Visual Studio Code | Geliştirme ortamı |
| Jira | Proje ve sprint yönetimi |
| Git ve GitHub | Sürüm kontrolü |
| ChatGPT | LLM destekli geliştirme ve dokümantasyon |

## 7. Veritabanı Tasarımı

Vize aşamasında oluşturulan temel iş alanı tabloları:

- customers
- service_officers
- technicians
- service_requests
- quotations

Temel ilişkisel tasarım beş tablo, dört yabancı anahtar ilişkisi ve 12 trigger içermektedir.

Final aşamasında Django kimlik doğrulama tabloları ve kullanıcı profili modeli eklenerek rol bazlı yetkilendirme sağlanmıştır.

PRIMARY KEY, FOREIGN KEY, NOT NULL, UNIQUE ve CHECK kısıtları ile trigger'lar veri bütünlüğünü desteklemektedir.

## 8. Servis Talebi Yaşam Döngüsü

Ortak süreç:

CREATED → ASSIGNED → INSPECTED → AWAITING_APPROVAL

Teklif kabul edilirse:

APPROVED → IN_REPAIR → REPAIRED → DELIVERED

Teklif reddedilirse:

CLOSED_REJECTED

DELIVERED ve CLOSED_REJECTED dışındaki durumlar açık servis talebi olarak kabul edilir.

## 9. Kurulum ve Çalıştırma

### 9.1. Projenin indirilmesi

```bash
git clone -b final-development https://github.com/pelintetk/Technical-Service-and-Repair-Tracking-System.git
cd Technical-Service-and-Repair-Tracking-System
```

### 9.2. Sanal ortam oluşturulması

```bash
python -m venv .venv
```

Windows Git Bash:

```bash
source .venv/Scripts/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### 9.3. Bağımlılıkların kurulması

```bash
python -m pip install -r requirements.txt
```

### 9.4. Veritabanının oluşturulması

Aşağıdaki komutlar yeni ve boş bir veritabanı için bir kez çalıştırılmalıdır.

```bash
python -c "import sqlite3; from pathlib import Path; c=sqlite3.connect('database/tsrts.db'); c.executescript(Path('database/schema.sql').read_text(encoding='utf-8')); c.close()"
```

Örnek verilerin eklenmesi:

```bash
python -c "import sqlite3; from pathlib import Path; c=sqlite3.connect('database/tsrts.db'); c.executescript(Path('database/seed.sql').read_text(encoding='utf-8')); c.close()"
```

Django migration işlemleri:

```bash
python manage.py migrate
```

### 9.5. Demo kullanıcılarının oluşturulması

```bash
python manage.py create_demo_users
```

Komut çalıştırıldığında en az sekiz karakterli bir demo şifresi belirlenmelidir.

| Kullanıcı adı | Rol |
|---|---|
| customer1 | Müşteri |
| customer2 | Müşteri |
| customer3 | Müşteri |
| officer1 | Servis görevlisi |
| officer2 | Servis görevlisi |
| technician1 | Teknisyen |
| technician2 | Teknisyen |

Yeni oluşturulan hesaplarda kurulum sırasında belirlenen şifre kullanılır. Mevcut hesapların şifreleri bu komutla değiştirilmez.

### 9.6. Uygulamanın çalıştırılması

```bash
python manage.py check
python manage.py runserver
```

Tarayıcı üzerinden aşağıdaki adres açılır:

http://127.0.0.1:8000/

## 10. SQL Raporlama

Vize aşamasında iki temel SQL raporlama sorgusu hazırlanmıştır:

- Seçilen teknisyene atanmış açık servis talepleri.
- Müşteri kararı bekleyen fiyat teklifleri.

Başlangıç örnek verileriyle gerçekleştirilen kontrollerde sırasıyla üç ve iki kayıt elde edilmiştir.

Bu raporlar final aşamasında web uygulamasına entegre edilmiştir.

DBeaver üzerinden database/tsrts.db dosyasına bağlanılarak database/queries.sql sorguları çalıştırılabilir.

## 11. Statik Test

Vize aşamasında dört statik inceleme yöntemi değerlendirilmiştir:

1. Informal Review
2. Walkthrough
3. Technical Review
4. Inspection

Kontrol listesi temelli Informal Review yöntemi uygulanmıştır.

Final aşamasında yeni uyarı modülü altı kontrol kriteri üzerinden incelenmiştir.

| Sonuç | Sayı |
|---|---:|
| Uygun | 5 |
| Risk tespit edilen | 1 |
| Toplam | 6 |

Tespit edilen risk, tarih bilgilerinin metin formatında saklanması ve tutarlı tarih formatına ihtiyaç duyulmasıdır.

Detaylı rapor: docs/Final_Static_Testing.md

## 12. Dinamik Testler

Dinamik testlerde Django Test Client kullanılmıştır. Testler uygulamanın gerçek endpoint'leri ve SQLite veritabanı üzerinden gerçekleştirilmiştir.

| Test ID | Senaryo | Nihai sonuç |
|---|---|---|
| TC01 | Servis talebi oluşturma | PASS |
| TC02 | Onaysız onarımın engellenmesi | PASS |
| TC03 | Teknisyen atama | PASS |
| TC04 | Onay sonrası onarım | PASS |
| TC05 | Teklif reddetme | PASS |
| TC06 | Erken teslimatın engellenmesi | PASS |
| TC07 | 47 saatlik teklif | PASS |
| TC08 | 48 saatlik teklif | PASS |
| TC09 | 49 saatlik teklif | PASS |
| TC10 | Kabul sonrası uyarının kaldırılması | PASS |
| TC11 | Ret sonrası uyarının kaldırılması | PASS |
| TC12 | Boş uyarı listesi | PASS |
| TC13 | Yetkisiz erişimin engellenmesi | PASS |

### Test sonuçları

| Aşama | Toplam | PASS | FAIL | BLOCKED |
|---|---:|---:|---:|---:|
| Baseline | 2 | 2 | 0 | 0 |
| İlk dinamik test | 13 | 9 | 4 | 0 |
| Retest | 13 | 13 | 0 | 0 |

Nihai test başarı oranı: %100.

### Regresyon testleri

TC01 ve TC02 yeni modül geliştirilmeden önce ve geliştirildikten sonra çalıştırılmıştır. Her iki aşamada da başarılı sonuç alınmıştır.

### Testlerin yeniden çalıştırılması

Test scripti belirli demo kayıtlarına bağlıdır. Orijinal test ortamında 2 numaralı teklif PENDING, 2 numaralı servis talebi AWAITING_APPROVAL, 1 numaralı talep IN_REPAIR ve 8 numaralı talep CREATED durumundadır.

Temiz kurulumda aynı test ön koşulları sağlanmalıdır. Özellikle 8 numaralı servis talebi baseline çalışması sırasında oluşturulmuştur ve başlangıç SQL verilerinde bulunmamaktadır.

TC10 ve TC11 için 2 numaralı teklif en az 48 saatlik olmalıdır.

Test komutu:

```bash
python manage.py shell -c "import service.final_tests"
```

Testler sırasında yapılan veritabanı değişiklikleri transaction rollback yöntemiyle geri alınmaktadır.

### Test kanıtları

- evidence/final/baseline/TC01_before.txt
- evidence/final/baseline/TC02_before.txt
- evidence/final/dynamic/test_results_initial.txt
- evidence/final/dynamic/test_results_retest.txt

## 13. Hata Yönetimi ve Retest

İlk test çalıştırmasında TC04, TC05, TC10 ve TC11 başarısız olmuştur.

Kök neden analizinde, 2 numaralı teklifin sahibi customer2 olmasına rağmen testlerde customer1 hesabının kullanıldığı belirlenmiştir.

Test verisi düzeltilmiş, uygulama kaynak kodunda değişiklik yapılmadan testler tekrar çalıştırılmıştır.

Retest sonucunda 13 testin tamamı başarılı olmuştur.

Bu bulgu uygulama hatası değil, test verisi seçim hatası olarak sınıflandırılmıştır.

Jira kaydı: TSRTS-47.

## 14. Proje Yönetimi

Proje Jira üzerinden on sprint halinde yönetilmiştir.

| Sprint | İçerik | Planlanan süre |
|---|---|---:|
| 1 | Gereksinim analizi ve planlama | 45 dk |
| 2 | Sistem tasarımı | 45 dk |
| 3 | Veritabanı uygulaması | 40 dk |
| 4 | Statik test ve inceleme | 30 dk |
| 5 | Vize dokümantasyonu ve teslim | 35 dk |
| 6 | Final uygulama geliştirme | 55 dk |
| 7 | Baseline testing | 20 dk |
| 8 | Yeni uyarı modülü | 30 dk |
| 9 | Statik ve dinamik testler | 45 dk |
| 10 | Hata yönetimi ve final teslimi | 45 dk |

Toplam planlanan süre: 390 dakika. Bu değer gerçekleşen çalışma süresi değildir.

Jira proje anahtarı: TSRTS

Jira bağlantısı: https://st-team-w418v5nf.atlassian.net/jira/software/projects/TSRTS/boards/35/backlog

## 15. Proje Dosya Yapısı

```text
Technical-Service-and-Repair-Tracking-System/
├── config/
├── service/
│   ├── management/
│   ├── migrations/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── decorators.py
│   ├── urls.py
│   └── final_tests.py
├── database/
│   ├── schema.sql
│   ├── seed.sql
│   └── queries.sql
├── diagrams/
├── docs/
├── evidence/
│   └── final/
│       ├── baseline/
│       └── dynamic/
├── presentation/
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

Vize aşamasına ait gereksinim dokümanları, statik inceleme raporu ve diyagramlar korunmuştur.

## 16. LLM Kullanımı ve Bireysel Katkı

Proje Pelin Tetik tarafından bireysel olarak yürütülmüştür.

ChatGPT'den aşağıdaki konularda destek alınmıştır:

- Gereksinim analizi ve sistem tasarımı.
- SQL ve Django kaynak kodu geliştirme.
- UML diyagramlarının hazırlanması.
- Statik inceleme ve test senaryosu tasarımı.
- Otomatik test scriptinin geliştirilmesi.
- Hata analizi ve retest.
- Teknik dokümantasyon.

Önerilen kodlar yerel geliştirme ortamında çalıştırılmış, uygulama davranışları incelenmiş ve test sonuçları gerçek terminal çıktılarıyla belgelenmiştir.

İlk test çalıştırmasında tespit edilen yanlış müşteri hesabı seçimi, LLM tarafından üretilen test kodunun da doğrulanması gerektiğini göstermiştir.

## 17. Sonuç ve Sınırlılıklar

Final aşamasında çalışan web uygulaması geliştirilmiş, mevcut fonksiyonlar uygulamaya aktarılmış ve kurallı teklif uyarı modülü eklenmiştir.

Nihai dinamik test çalıştırmasında 13 PASS, 0 FAIL ve 0 BLOCKED sonucu elde edilmiştir.

Bu sonuçlar yazılımın tamamen hatasız olduğunu göstermez. Performans, kapsamlı güvenlik, eş zamanlı kullanıcı işlemleri ve tüm olası veri kombinasyonları test edilmemiştir.

Tarih bilgilerinin tutarlı formatta saklanması statik incelemede belirlenen bir risk olarak izlenmelidir.