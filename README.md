# Kutuphane Yonetim Sistemi

Is Yeri Egitimi kapsaminda DataCamp ile Python + SQL + GitHub kullanilarak Fatma Idil Akgul tarafindan yapilmistir.

---

## Proje Hakkinda

Bu proje, bir kutuphanenin temel islemlerini yonetmek icin gelistirilmis komut satiri (CLI) uygulamasidir. Python ile yazilmis olup SQLite veritabani kullanmaktadir.

### Kullanilan Teknolojiler

| Teknoloji  | Versiyon | Kullanim Amaci               |
|------------|----------|------------------------------|
| Python     | 3.8+     | Ana programlama dili         |
| SQLite3    | 3.x      | Veritabani (Python'da yerlesik) |
| pytest     | 9.x      | Otomatik testler             |
| Git/GitHub | -        | Versiyon kontrolu            |

---

## Proje Yapisi

```
kutuphane_yonetim_sistemi/
│
├── main.py                      # Ana uygulama - CLI menusu
│
├── database/
│   ├── veritabani.py            # Veritabani baglantisi ve tablo kurulumu
│   ├── kitap_islemleri.py       # Kitap CRUD islemleri
│   ├── uye_islemleri.py         # Uye CRUD islemleri
│   └── odunc_islemleri.py       # Odunc alma / iade islemleri
│
├── tests/
│   └── test_kutuphane.py        # 17 adet otomatik test
│
├── docs/
│   └── veritabani_semasi.md     # Veritabani sema belgesi
│
├── requirements.txt             # Gerekli kutuphaneler
└── README.md                    # Bu dosya
```

---

## Veritabani Semasi

Uygulama uc tablo kullanir ve bu tablolar SQL FOREIGN KEY ile birbirine baglidir:

```
+-----------------+        +----------------------+        +--------------------+
|    uyeler       |        |     odunc_alma       |        |     kitaplar       |
+-----------------+        +----------------------+        +--------------------+
| id (PK)         |<--+    | id (PK)              |    +-->| id (PK)            |
| ad_soyad        |   +----| uye_id (FK)          |    |   | isbn (UNIQUE)      |
| email (UNIQUE)  |        | kitap_id (FK) --------+    |   | baslik             |
| telefon         |        | odunc_tarihi         |        | yazar              |
| kayit_tarihi    |        | beklenen_iade        |        | yil                |
+-----------------+        | iade_tarihi          |        | kopya_sayisi       |
                           +----------------------+        | musait_kopya       |
                                                          +--------------------+
```

Not: iade_tarihi IS NULL oldugunda kitap hala oduncte demektir.

---

## Ozellikler

### Kitap Yonetimi (CRUD)
- Yeni kitap ekleme (ISBN, baslik, yazar, yil, kopya sayisi)
- Tum kitaplari / sadece musait kitaplari listeleme
- Baslik veya yazar adina gore arama (LIKE operatoru)
- Kitap bilgilerini guncelleme
- Kitap silme (oduncte olanlar silinemez)

### Uye Yonetimi (CRUD)
- Yeni uye kaydetme (email benzersizligi korunur)
- Uye arama (isim veya email)
- Uye bilgilerini guncelleme
- Uye silme (aktif oducu olanlar silinemez)
- Uyenin odunc gecmisini goruntuleme (JOIN kullanimi)

### Odunc / Iade Islemleri
- Kitap odunc verme (musaitlik otomatik kontrol edilir)
- Kitap iade alma (gec iade uyarisi gosterilir)
- Aktif oduncleri listeleme
- Gecikmiş kitaplari tespit etme (DATE('now') kullanimi)

### Istatistikler
- Toplam kitap, kopya, uye sayilari
- Aktif ve gecikmiş odunc sayilari
- En cok odunc alinan kitaplar (GROUP BY kullanimi)

---

## Kurulum ve Calistirma

### 1. Repoyu klonla
```bash
git clone https://github.com/fatmaidilakgul/kutuphane-yonetim-sistemi.git
cd kutuphane-yonetim-sistemi
```

### 2. Gereksinimleri yukle
```bash
pip install -r requirements.txt
```

### 3. Uygulamayi baslat
```bash
python main.py
```

Ilk calistirmada veritabani otomatik olusturulur ve ornek veriler eklenir.

---

## Testleri Calistirma

```bash
python -m pytest tests/ -v
```

Beklenen cikti:
```
tests/test_kutuphane.py::TestKitapIslemleri::test_kitap_ekleme        PASSED
tests/test_kutuphane.py::TestKitapIslemleri::test_tekrarlanan_isbn     PASSED
... (17 test toplamda)
============================== 17 passed in 0.07s ==============================
```

### Test Kapsami
| Test Sinifi        | Test Sayisi | Kapsam       |
|--------------------|-------------|--------------|
| TestKitapIslemleri | 7           | Kitap CRUD   |
| TestUyeIslemleri   | 4           | Uye CRUD     |
| TestOduncIslemleri | 6           | Odunc / Iade |

---

## Kullandigim SQL Kavramlari

Bu projede DataCamp SQL egitiminde ogrendigim asagidaki kavramlari kullandim:

```sql
-- CREATE TABLE: Tablo olusturma
CREATE TABLE IF NOT EXISTS kitaplar (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    isbn TEXT UNIQUE NOT NULL, ...
);

-- INSERT INTO: Yeni kayit ekleme
INSERT INTO kitaplar (isbn, baslik, yazar) VALUES (?, ?, ?);

-- SELECT + WHERE: Kosullu sorgulama
SELECT * FROM kitaplar WHERE musait_kopya > 0;

-- LIKE: Metin aramasi
SELECT * FROM kitaplar WHERE baslik LIKE '%Python%';

-- INNER JOIN: Iki tabloyu birlestirme
SELECT u.ad_soyad, k.baslik
FROM odunc_alma o
INNER JOIN uyeler u ON o.uye_id = u.id
INNER JOIN kitaplar k ON o.kitap_id = k.id;

-- GROUP BY + COUNT: Gruplama
SELECT k.baslik, COUNT(*) AS odunc_sayisi
FROM odunc_alma o
INNER JOIN kitaplar k ON o.kitap_id = k.id
GROUP BY k.id ORDER BY odunc_sayisi DESC;

-- UPDATE: Guncelleme
UPDATE kitaplar SET musait_kopya = musait_kopya - 1 WHERE id = ?;

-- DATE fonksiyonlari
WHERE DATE('now') > beklenen_iade  -- Gecikmiş oduncler
```

---

## Gelistirici

**Fatma Idil Akgul**
240206427@ostimteknik.edu.tr
OSTiM Teknik Universitesi | Bilgisayar Muhendisligi Ogrencisi

---

## Referanslar

- [Python sqlite3 Dokumantasyonu](https://docs.python.org/3/library/sqlite3.html)
- [DataCamp SQL Data Fundamentals](https://www.datacamp.com)
- [pytest Dokumantasyonu](https://docs.pytest.org)
