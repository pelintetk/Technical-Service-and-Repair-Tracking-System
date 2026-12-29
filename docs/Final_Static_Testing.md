# TSRTS – Final Static Testing

**Prepared by:** Pelin Tetik  
**Date:** 29.12.2026  
**Review Method:** Informal Review  
**Jira Issues:** TSRTS-75, TSRTS-76

## 1. İncelemenin Amacı

LLM desteğiyle geliştirilen Rule-Based Alert Module kaynak kodunun FR09 ve FR10 gereksinimlerine, kabul kriterlerine ve mevcut sistem tasarımına uygunluğunun kod çalıştırılmadan değerlendirilmesidir.

## 2. Static Testing Checklist

| ID | Kontrol kriteri | İncelenecek konum |
|---|---|---|
| SC01 | Tam 48 saatlik teklifler uyarı kapsamına dahil ediliyor mu? | service/views.py – quotation_alerts |
| SC02 | Yalnızca PENDING ve AWAITING_APPROVAL koşullarını sağlayan teklifler gösteriliyor mu? | service/views.py – quotation_alerts |
| SC03 | Uyarı ekranına yalnızca servis görevlisi erişebiliyor mu? | service/views.py – role_required |
| SC04 | Uyarılar ekran yenilendiğinde yeniden hesaplanıyor mu? | service/views.py ve quotation_alerts.html |
| SC05 | Gecikmiş teklif bulunmadığında uygun mesaj gösteriliyor mu? | quotation_alerts.html |
| SC06 | Tarih karşılaştırması mevcut veritabanı tarih formatıyla uyumlu mu? | service/views.py ve service/models.py |

## 3. Statik İnceleme Bulguları

| ID | Kod konumu | İnceleme bulgusu | Sonuç |
|---|---|---|---|
| SC01 | views.py:520–527 | 48 saatlik eşik timedelta ile hesaplanmaktadır. created_at__lte kullanıldığı için tam 48 saatlik teklifler kapsama dahildir. | Uygun |
| SC02 | views.py:524–527 | PENDING ve AWAITING_APPROVAL filtreleri birlikte uygulanmaktadır. Kabul veya ret edilen teklifler kapsam dışındadır. | Uygun |
| SC03 | views.py:517, decorators.py:13–46 | Rol dekoratörü yalnızca geçerli servis görevlisi profiline sahip kullanıcıların erişimine izin vermektedir. | Uygun |
| SC04 | views.py:520–540, quotation_alerts.html:68–71 | Refresh Alerts bağlantısı yeni istek oluşturmaktadır. Her istekte eşik ve uyarı listesi yeniden hesaplanmaktadır. | Uygun |
| SC05 | quotation_alerts.html:60–66 | Uyarı listesi boş olduğunda No overdue quotations found mesajı gösterilmektedir. | Uygun |
| SC06 | models.py:139–144, views.py:520–527 | Tarihler TextField olarak tutulmakta ve CURRENT_TIMESTAMP ile oluşturulmaktadır. Metinsel karşılaştırma tutarlı UTC tarih formatına bağlıdır. | Risk tespit edildi |

## 4. Risk Değerlendirmesi

**Risk ID:** SR01

**Konum:** service/models.py:139–144 ve service/views.py:520–527

**Bulgu:** Tarih bilgilerinin metin olarak saklanması, farklı tarih formatlarında veri girilmesi durumunda yanlış karşılaştırma yapılmasına neden olabilir.

**Etki:** Gecikmiş tekliflerin uyarı listesine hatalı şekilde dahil edilmesi veya listeden çıkarılması.

**Severity:** Low

**Öneri:** UTC tarih formatının tutarlı tutulması ve sınır değer testleriyle karşılaştırma mantığının doğrulanması. Gelecekte uygun bir tarih veri tipine geçiş değerlendirilebilir.

**Durum:** Risk kaydedildi. Gerçek bir çalışma zamanı hatası henüz gözlemlenmedi.

## 5. Genel Değerlendirme

Informal Review yöntemiyle altı kontrol kriteri incelenmiştir.

- Uygun bulunan kriter: 5
- Kısmi doğrulanan kriter: 0
- Risk tespit edilen kriter: 1

İnceleme sırasında kaynak kod çalıştırılmamıştır. Tespit edilen risk, dinamik testlerde ayrıca değerlendirilecektir.

İnceleme ChatGPT desteğiyle kaynak kod satırları üzerinden gerçekleştirilmiştir. Statik inceleme sonuçları sistemin tamamen hatasız olduğunu garanti etmemektedir.