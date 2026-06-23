"""
veritabani.py - Kütüphane Yönetim Sistemi Veritabanı Kurulum Modülü

Geliştirici: Fatma İdil Akgül (240206427@ostimteknik.edu.tr)

Bu modül:
- SQLite veritabanı bağlantısını oluşturur
- Kitap, Üye ve Ödünç_Alma tablolarını kurar
- Örnek verilerle veritabanını doldurur

Öğrenilen konular: SQL CREATE TABLE, INSERT, veritabanı bağlantısı
"""

import sqlite3  # Python'un yerleşik SQL kütüphanesi
import os

# Veritabanı dosyasının kaydedileceği yol
VERITABANI_YOLU = os.path.join(os.path.dirname(__file__), "kutuphane.db")


def baglanti_olustur():
    """
    SQLite veritabanına bağlantı kurar.
    
    Returns:
        sqlite3.Connection: Veritabanı bağlantı nesnesi
    """
    baglanti = sqlite3.connect(VERITABANI_YOLU)
    # Yabancı anahtar desteğini etkinleştir (ilişkisel bütünlük için)
    baglanti.execute("PRAGMA foreign_keys = ON")
    return baglanti


def tablolari_olustur(baglanti):
    """
    Üç ana tabloyu oluşturur:
    1. kitaplar   - Kütüphanedeki kitapların bilgileri
    2. uyeler     - Kütüphane üyelerinin bilgileri
    3. odunc_alma - Hangi üye hangi kitabı ödünç aldı
    
    Args:
        baglanti: SQLite bağlantı nesnesi
    """
    cursor = baglanti.cursor()

    # --- KITAPLAR TABLOSU ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS kitaplar (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,  -- Otomatik artan kimlik
            isbn        TEXT    UNIQUE NOT NULL,            -- Benzersiz kitap kodu
            baslik      TEXT    NOT NULL,                   -- Kitap adı
            yazar       TEXT    NOT NULL,                   -- Yazar adı
            yil         INTEGER,                            -- Yayın yılı
            kopya_sayisi INTEGER DEFAULT 1,                 -- Kütüphanedeki kopya adedi
            musait_kopya INTEGER DEFAULT 1                  -- Şu an ödünç verilebilecek kopya
        )
    """)

    # --- UYELER TABLOSU ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS uyeler (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            ad_soyad    TEXT    NOT NULL,
            email       TEXT    UNIQUE NOT NULL,            -- Email benzersiz olmalı
            telefon     TEXT,
            kayit_tarihi DATE   DEFAULT (DATE('now'))       -- Kayıt tarihi otomatik atanır
        )
    """)

    # --- ODUNC_ALMA TABLOSU ---
    # Bu tablo kitaplar ve uyeler tablolarını birbirine bağlar (JOIN ilişkisi)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS odunc_alma (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            uye_id          INTEGER NOT NULL,
            kitap_id        INTEGER NOT NULL,
            odunc_tarihi    DATE DEFAULT (DATE('now')),     -- Bugünün tarihi otomatik
            iade_tarihi     DATE,                           -- NULL = henüz iade edilmedi
            beklenen_iade   DATE NOT NULL,                  -- Ne zamana kadar iade edilmeli
            FOREIGN KEY (uye_id)   REFERENCES uyeler(id),  -- Üye tablosuyla ilişki
            FOREIGN KEY (kitap_id) REFERENCES kitaplar(id) -- Kitap tablosuyla ilişki
        )
    """)

    baglanti.commit()  # Değişiklikleri kaydet
    print("✅ Tablolar başarıyla oluşturuldu.")


def ornek_veri_ekle(baglanti):
    """
    Sistemi test etmek için örnek kitap ve üye verileri ekler.
    Veriler zaten varsa tekrar eklemez.
    
    Args:
        baglanti: SQLite bağlantı nesnesi
    """
    cursor = baglanti.cursor()

    # Zaten veri var mı kontrol et
    cursor.execute("SELECT COUNT(*) FROM kitaplar")
    if cursor.fetchone()[0] > 0:
        print("ℹ️  Örnek veriler zaten mevcut, tekrar eklenmedi.")
        return

    # Örnek kitaplar
    ornek_kitaplar = [
        ("978-975-07-0116-3", "Saatleri Ayarlama Enstitüsü", "Ahmet Hamdi Tanpınar", 1961, 3, 3),
        ("978-975-342-063-9", "Tutunamayanlar",              "Oğuz Atay",            1972, 2, 2),
        ("978-975-07-1234-4", "İnce Memed",                  "Yaşar Kemal",          1955, 4, 4),
        ("978-0-06-112008-4", "To Kill a Mockingbird",        "Harper Lee",           1960, 2, 2),
        ("978-0-7432-7356-5", "1984",                         "George Orwell",        1949, 3, 3),
        ("978-975-999-123-1", "Python ile Programlama",       "Guido van Rossum",     2020, 5, 5),
        ("978-975-999-456-2", "SQL Temelleri",                "Joe Celko",            2019, 2, 2),
    ]

    cursor.executemany("""
        INSERT INTO kitaplar (isbn, baslik, yazar, yil, kopya_sayisi, musait_kopya)
        VALUES (?, ?, ?, ?, ?, ?)
    """, ornek_kitaplar)

    # Örnek üyeler
    ornek_uyeler = [
        ("Ayşe Kaya",    "ayse.kaya@email.com",    "0532-111-2233"),
        ("Mehmet Demir", "mehmet.demir@email.com", "0533-444-5566"),
        ("Zeynep Çelik", "zeynep.celik@email.com", "0534-777-8899"),
        ("Ali Yıldız",   "ali.yildiz@email.com",   "0535-222-3344"),
    ]

    cursor.executemany("""
        INSERT INTO uyeler (ad_soyad, email, telefon)
        VALUES (?, ?, ?)
    """, ornek_uyeler)

    baglanti.commit()
    print("✅ Örnek veriler başarıyla eklendi.")


def veritabanini_baslat():
    """
    Ana başlatma fonksiyonu.
    Bağlantı kur, tabloları oluştur, örnek verileri ekle.
    
    Returns:
        sqlite3.Connection: Hazır veritabanı bağlantısı
    """
    baglanti = baglanti_olustur()
    tablolari_olustur(baglanti)
    ornek_veri_ekle(baglanti)
    return baglanti


if __name__ == "__main__":
    # Bu dosya doğrudan çalıştırıldığında veritabanını başlatır
    conn = veritabanini_baslat()
    print(f"\n📁 Veritabanı konumu: {VERITABANI_YOLU}")
    conn.close()
