# Veritabanı Şeması Belgesi

> **Geliştirici:** Fatma İdil Akgül — 240206427@ostimteknik.edu.tr

## Genel Bakış

Uygulama SQLite kullanır. Veritabanı dosyası `database/kutuphane.db` olarak kaydedilir.
İlk çalıştırmada otomatik oluşturulur.

---

## Tablolar

### 1. `kitaplar`

| Sütun | Tür | Kısıt | Açıklama |
|-------|-----|-------|----------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Benzersiz kitap kimliği |
| isbn | TEXT | UNIQUE, NOT NULL | Uluslararası kitap kodu |
| baslik | TEXT | NOT NULL | Kitabın adı |
| yazar | TEXT | NOT NULL | Yazar adı |
| yil | INTEGER | - | Yayın yılı (opsiyonel) |
| kopya_sayisi | INTEGER | DEFAULT 1 | Kütüphanedeki toplam kopya |
| musait_kopya | INTEGER | DEFAULT 1 | Şu an verilebilecek kopya |

### 2. `uyeler`

| Sütun | Tür | Kısıt | Açıklama |
|-------|-----|-------|----------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Benzersiz üye kimliği |
| ad_soyad | TEXT | NOT NULL | Üyenin tam adı |
| email | TEXT | UNIQUE, NOT NULL | E-posta adresi |
| telefon | TEXT | - | Telefon numarası (opsiyonel) |
| kayit_tarihi | DATE | DEFAULT DATE('now') | Sisteme kayıt tarihi |

### 3. `odunc_alma`

| Sütun | Tür | Kısıt | Açıklama |
|-------|-----|-------|----------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Ödünç kaydı kimliği |
| uye_id | INTEGER | FOREIGN KEY → uyeler.id | Kitabı alan üye |
| kitap_id | INTEGER | FOREIGN KEY → kitaplar.id | Ödünç alınan kitap |
| odunc_tarihi | DATE | DEFAULT DATE('now') | Kitabın alındığı tarih |
| beklenen_iade | DATE | NOT NULL | Son iade tarihi |
| iade_tarihi | DATE | NULL | İade tarihi (NULL = aktif ödünç) |

---

## İlişkiler

```
uyeler (1) ────────< odunc_alma >──────── (1) kitaplar
```

- Bir üye birden fazla kitap ödünç alabilir
- Bir kitabın birden fazla kopyası farklı üyelere verilebilir
- `iade_tarihi IS NULL` → O kayıt hâlâ aktif (iade edilmemiş)

---

## Önemli SQL Sorguları

### Müsait Kitapları Bul
```sql
SELECT * FROM kitaplar WHERE musait_kopya > 0;
```

### Aktif Ödünçleri Listele (JOIN örneği)
```sql
SELECT u.ad_soyad, k.baslik, o.beklenen_iade
FROM odunc_alma o
INNER JOIN uyeler u ON o.uye_id = u.id
INNER JOIN kitaplar k ON o.kitap_id = k.id
WHERE o.iade_tarihi IS NULL;
```

### Gecikmiş Kitapları Bul
```sql
SELECT u.ad_soyad, k.baslik, o.beklenen_iade
FROM odunc_alma o
INNER JOIN uyeler u ON o.uye_id = u.id
INNER JOIN kitaplar k ON o.kitap_id = k.id
WHERE o.iade_tarihi IS NULL
  AND DATE('now') > o.beklenen_iade;
```

### En Popüler Kitaplar (GROUP BY örneği)
```sql
SELECT k.baslik, COUNT(*) AS odunc_sayisi
FROM odunc_alma o
INNER JOIN kitaplar k ON o.kitap_id = k.id
GROUP BY k.id, k.baslik
ORDER BY odunc_sayisi DESC
LIMIT 5;
```
