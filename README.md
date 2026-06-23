# 📖 Kütüphane Yönetim Sistemi

> İş Yeri Eğitimi kapsamında DataCamp ile Python + SQL + GitHub kullanılarak Fatma İdil Akgül tarafından yapılmıştır.

---

## 📋 Proje Hakkında

Bu proje, bir kütüphanenin temel işlemlerini yönetmek için geliştirilmiş komut satırı (CLI) uygulamasıdır. Python ile yazılmış olup SQLite veritabanı kullanmaktadır.

### Kullanılan Teknolojiler

| Teknoloji | Versiyon | Kullanım Amacı |
|-----------|----------|----------------|
| Python    | 3.8+     | Ana programlama dili |
| SQLite3   | 3.x      | Veritabanı (Python'da yerleşik) |
| pytest    | 9.x      | Otomatik testler |
| Git/GitHub| -        | Versiyon kontrolü |

---

## 🗂️ Proje Yapısı

```
kutuphane_yonetim_sistemi/
│
├── main.py                      # Ana uygulama — CLI menüsü
│
├── database/
│   ├── veritabani.py            # Veritabanı bağlantısı ve tablo kurulumu
│   ├── kitap_islemleri.py       # Kitap CRUD işlemleri
│   ├── uye_islemleri.py         # Üye CRUD işlemleri
│   └── odunc_islemleri.py       # Ödünç alma / iade işlemleri
│
├── tests/
│   └── test_kutuphane.py        # 17 adet otomatik test
│
├── docs/
│   └── veritabani_semasi.md     # Veritabanı şema belgesi
│
├── requirements.txt             # Gerekli kütüphaneler
└── README.md                    # Bu dosya
```

---

## 🗃️ Veritabanı Şeması

Uygulama üç tablo kullanır ve bu tablolar SQL `FOREIGN KEY` ile birbirine bağlıdır:

```
┌─────────────────┐        ┌──────────────────────┐        ┌────────────────────┐
│    uyeler       │        │     odunc_alma        │        │     kitaplar       │
├─────────────────┤        ├──────────────────────┤        ├────────────────────┤
│ id (PK)         │◄──┐    │ id (PK)              │    ┌──►│ id (PK)            │
│ ad_soyad        │   └────│ uye_id (FK)          │    │   │ isbn (UNIQUE)      │
│ email (UNIQUE)  │        │ kitap_id (FK) ────────┘    │   │ baslik             │
│ telefon         │        │ odunc_tarihi          │        │ yazar              │
│ kayit_tarihi    │        │ beklenen_iade         │        │ yil                │
└─────────────────┘        │ iade_tarihi (NULL=aktif)│      │ kopya_sayisi       │
                           └──────────────────────┘        │ musait_kopya       │
                                                           └────────────────────┘
```

> **Not:** `iade_tarihi IS NULL` → Kitap hâlâ ödünçte demektir.

---

## ⚡ Özellikler

### 📚 Kitap Yönetimi (CRUD)
- ✅ Yeni kitap ekleme (ISBN, başlık, yazar, yıl, kopya sayısı)
- ✅ Tüm kitapları / sadece müsait kitapları listeleme
- ✅ Başlık veya yazar adına göre arama (`LIKE` operatörü)
- ✅ Kitap bilgilerini güncelleme
- ✅ Kitap silme (ödünçte olanlar silinemez)

### 👥 Üye Yönetimi (CRUD)
- ✅ Yeni üye kaydetme (email benzersizliği korunur)
- ✅ Üye arama (isim veya email)
- ✅ Üye bilgilerini güncelleme
- ✅ Üye silme (aktif ödüncü olanlar silinemez)
- ✅ Üyenin ödünç geçmişini görüntüleme (`JOIN` kullanımı)

### 🔖 Ödünç / İade İşlemleri
- ✅ Kitap ödünç verme (müsaitlik otomatik kontrol edilir)
- ✅ Kitap iade alma (geç iade uyarısı gösterilir)
- ✅ Aktif ödünçleri listeleme
- ✅ Gecikmiş kitapları tespit etme (`DATE('now')` kullanımı)

### 📊 İstatistikler
- ✅ Toplam kitap, kopya, üye sayıları
- ✅ Aktif ve gecikmiş ödünç sayıları
- ✅ En çok ödünç alınan kitaplar (`GROUP BY` kullanımı)

---

## 🚀 Kurulum ve Çalıştırma

### 1. Repoyu klonla
```bash
git clone https://github.com/fatmaidilakgul/kutuphane-yonetim-sistemi.git
cd kutuphane-yonetim-sistemi
```

### 2. Gereksinimleri yükle
```bash
pip install -r requirements.txt
```

### 3. Uygulamayı başlat
```bash
python main.py
```

İlk çalıştırmada veritabanı otomatik oluşturulur ve örnek veriler eklenir.

---

## 🧪 Testleri Çalıştırma

```bash
python -m pytest tests/ -v
```

**Beklenen çıktı:**
```
tests/test_kutuphane.py::TestKitapIslemleri::test_kitap_ekleme        PASSED
tests/test_kutuphane.py::TestKitapIslemleri::test_tekrarlanan_isbn     PASSED
... (17 test toplamda)
============================== 17 passed in 0.07s ==============================
```

### Test Kapsamı
| Test Sınıfı | Test Sayısı | Kapsam |
|-------------|-------------|--------|
| TestKitapIslemleri | 7 | Kitap CRUD |
| TestUyeIslemleri | 4 | Üye CRUD |
| TestOduncIslemleri | 6 | Ödünç / İade |

---

## 📝 Kullandığım SQL Kavramları

Bu projede DataCamp SQL eğitiminde öğrendiğim aşağıdaki kavramları kullandım:

```sql
-- CREATE TABLE: Tablo oluşturma
CREATE TABLE IF NOT EXISTS kitaplar (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    isbn TEXT UNIQUE NOT NULL, ...
);

-- INSERT INTO: Yeni kayıt ekleme
INSERT INTO kitaplar (isbn, baslik, yazar) VALUES (?, ?, ?);

-- SELECT + WHERE: Koşullu sorgulama
SELECT * FROM kitaplar WHERE musait_kopya > 0;

-- LIKE: Metin araması
SELECT * FROM kitaplar WHERE baslik LIKE '%Python%';

-- INNER JOIN: İki tabloyu birleştirme
SELECT u.ad_soyad, k.baslik
FROM odunc_alma o
INNER JOIN uyeler u ON o.uye_id = u.id
INNER JOIN kitaplar k ON o.kitap_id = k.id;

-- GROUP BY + COUNT: Gruplama
SELECT k.baslik, COUNT(*) AS odunc_sayisi
FROM odunc_alma o
INNER JOIN kitaplar k ON o.kitap_id = k.id
GROUP BY k.id ORDER BY odunc_sayisi DESC;

-- UPDATE: Güncelleme
UPDATE kitaplar SET musait_kopya = musait_kopya - 1 WHERE id = ?;

-- DATE fonksiyonları
WHERE DATE('now') > beklenen_iade  -- Gecikmiş ödünçler
```

---

## 👤 Geliştirici

**Fatma İdil Akgül**  
📧 240206427@ostimteknik.edu.tr  
OSTİM Teknik Üniversitesi | Bilgisayar Mühendisliği Öğrencisi | Python + SQL + GitHub

---

## 📚 Referanslar

- [Python sqlite3 Dokümantasyonu](https://docs.python.org/3/library/sqlite3.html)
- [DataCamp SQL Data Fundamentals](https://www.datacamp.com)
- [pytest Dokümantasyonu](https://docs.pytest.org)
