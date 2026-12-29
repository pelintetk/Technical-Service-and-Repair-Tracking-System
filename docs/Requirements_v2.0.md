# TSRTS – Requirements v2.0

**Project:** Technical Service and Repair Tracking System  
**Author:** Pelin Tetik  
**Date:** 29.12.2026  
**Version:** 2.0

## 1. Değişiklik Kapsamı

Mevcut v1.1 dokümanındaki FR01–FR08 ve NFR01–NFR03 gereksinimleri korunmuştur. Sisteme Rule-Based Alert Module eklenmiştir.

## 2. Yeni Fonksiyonel Gereksinimler

**FR09 – Overdue Quotation Alerts**

Sistem, en az 48 saattir müşteri onayı bekleyen teklifleri servis görevlisine uyarı olarak göstermelidir.

**FR10 – Alert Re-evaluation**

Sistem, uyarı ekranı her açıldığında veya yenilendiğinde teklifleri yeniden değerlendirmelidir. Kabul veya ret edilen teklifler uyarı listesinden çıkarılmalıdır.

## 3. Acceptance Criteria

- AC01: 47 saatlik bekleyen teklif için uyarı gösterilmez.
- AC02: 48 saatlik bekleyen teklif için uyarı gösterilir.
- AC03: 49 saatlik bekleyen teklif için uyarı gösterilir.
- AC04: Kabul veya ret edilen teklif için uyarı gösterilmez.
- AC05: Yalnızca servis görevlisi uyarı ekranına erişebilir.
- AC06: Gecikmiş teklif bulunmadığında bilgilendirme mesajı gösterilir.

## 4. Tasarım Kararları

48 saatlik eşik proje kapsamında belirlenmiştir. Uyarılar mevcut teklif tarihi, karar bilgisi ve servis talebi durumu kullanılarak hesaplanmaktadır.

Yeni tablo veya sütun gerekmemektedir. Bu nedenle ERD ve veritabanı şeması değiştirilmemiştir.

Use Case ve Sequence modelleri yeni modülü kapsayacak şekilde güncellenecektir.

## 5. Doğrulama Durumu

Yeni modülün ilk arayüz çalıştırmasında iki gecikmiş teklif görüntülenmiştir. Sınır değer, yetkilendirme, yeniden değerlendirme ve regression testleri Sprint 9 kapsamında gerçekleştirilecektir.