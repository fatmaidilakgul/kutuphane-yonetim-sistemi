"""
test_kutuphane.py - Kütüphane Yönetim Sistemi Test Durumları

Python'un dahili unittest kütüphanesi ile yazılmış test dosyası.
Her test, bir işlevin doğru çalışıp çalışmadığını kontrol eder.

Çalıştırmak için: python -m pytest tests/ -v
veya            : python tests/test_kutuphane.py

Öğrenilen konular: unittest, assertEqual, assertIsNotNone, geçici veritabanı
"""

import unittest
import sqlite3
import sys
import os

# Ana dizini Python yoluna ekle
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from database.veritabani import tablolari_olustur
from database.kitap_islemleri import (
    kitap_ekle, kitaplari_listele, kitap_ara,
    kitap_guncelle, kitap_sil
)
from database.uye_islemleri import (
    uye_ekle, uyeleri_listele, uye_ara, uye_sil
)
from database.odunc_islemleri import (
    kitap_odunc_ver, kitap_iade_al, aktif_oduncleri_listele
)


class TestKitapIslemleri(unittest.TestCase):
    """
    Kitap CRUD işlemlerini test eden sınıf.
    Her test öncesi temiz bir veritabanı oluşturulur.
    """

    def setUp(self):
        """
        Her testten önce çalışır.
        ':memory:' → RAM'de geçici veritabanı oluşturur, dosya yazmaz.
        """
        self.baglanti = sqlite3.connect(":memory:")
        self.baglanti.execute("PRAGMA foreign_keys = ON")
        tablolari_olustur(self.baglanti)

    def tearDown(self):
        """Her testten sonra bağlantıyı kapat."""
        self.baglanti.close()

    def test_kitap_ekleme(self):
        """Yeni kitap eklenebilmeli ve ID döndürmeli."""
        kitap_id = kitap_ekle(
            self.baglanti,
            isbn="978-000-001",
            baslik="Test Kitabı",
            yazar="Test Yazar",
            yil=2024,
            kopya_sayisi=2
        )
        # assertIsNotNone: kitap_id None olmamalı (yani ekleme başarılı olmalı)
        self.assertIsNotNone(kitap_id)
        self.assertGreater(kitap_id, 0)  # ID 0'dan büyük olmalı

    def test_tekrarlanan_isbn_eklenmemeli(self):
        """Aynı ISBN ile iki kitap eklenememeli."""
        kitap_ekle(self.baglanti, "978-000-002", "Kitap 1", "Yazar 1")
        # Aynı ISBN tekrar eklenmeye çalışılıyor
        sonuc = kitap_ekle(self.baglanti, "978-000-002", "Kitap 2", "Yazar 2")
        self.assertIsNone(sonuc)  # Hata durumunda None dönmeli

    def test_kitap_listeleme(self):
        """Eklenen kitaplar listelenebilmeli."""
        kitap_ekle(self.baglanti, "978-111-001", "Kitap A", "Yazar A")
        kitap_ekle(self.baglanti, "978-111-002", "Kitap B", "Yazar B")

        liste = kitaplari_listele(self.baglanti)
        self.assertEqual(len(liste), 2)  # 2 kitap olmalı

    def test_kitap_arama_baslik(self):
        """Başlığa göre arama çalışmalı."""
        kitap_ekle(self.baglanti, "978-222-001", "Python Programlama", "Guido")
        kitap_ekle(self.baglanti, "978-222-002", "Java Temelleri", "James")

        sonuclar = kitap_ara(self.baglanti, "Python")
        self.assertEqual(len(sonuclar), 1)
        self.assertEqual(sonuclar[0][2], "Python Programlama")

    def test_kitap_guncelleme(self):
        """Kitap başlığı güncellenebilmeli."""
        kitap_id = kitap_ekle(self.baglanti, "978-333-001", "Eski Başlık", "Yazar")
        basari = kitap_guncelle(self.baglanti, kitap_id, baslik="Yeni Başlık")

        self.assertTrue(basari)

        # Veritabanından kontrol et
        cursor = self.baglanti.cursor()
        cursor.execute("SELECT baslik FROM kitaplar WHERE id = ?", (kitap_id,))
        baslik = cursor.fetchone()[0]
        self.assertEqual(baslik, "Yeni Başlık")

    def test_kitap_silme(self):
        """Kitap silinebilmeli."""
        kitap_id = kitap_ekle(self.baglanti, "978-444-001", "Silinecek Kitap", "Yazar")
        basari = kitap_sil(self.baglanti, kitap_id)

        self.assertTrue(basari)

        # Silindikten sonra liste boş olmalı
        liste = kitaplari_listele(self.baglanti)
        self.assertEqual(len(liste), 0)

    def test_olmayan_kitap_silinememeli(self):
        """Olmayan bir kitap silinmeye çalışılırsa False dönmeli."""
        sonuc = kitap_sil(self.baglanti, 9999)
        self.assertFalse(sonuc)


class TestUyeIslemleri(unittest.TestCase):
    """Üye CRUD işlemlerini test eden sınıf."""

    def setUp(self):
        self.baglanti = sqlite3.connect(":memory:")
        self.baglanti.execute("PRAGMA foreign_keys = ON")
        tablolari_olustur(self.baglanti)

    def tearDown(self):
        self.baglanti.close()

    def test_uye_ekleme(self):
        """Yeni üye eklenebilmeli."""
        uye_id = uye_ekle(self.baglanti, "Test Kullanıcı", "test@email.com", "0555-000-0000")
        self.assertIsNotNone(uye_id)
        self.assertGreater(uye_id, 0)

    def test_ayni_email_tekrarlamamali(self):
        """Aynı email ile iki üye kaydedilemez."""
        uye_ekle(self.baglanti, "Kullanıcı 1", "ayni@email.com")
        sonuc = uye_ekle(self.baglanti, "Kullanıcı 2", "ayni@email.com")
        self.assertIsNone(sonuc)

    def test_uye_arama(self):
        """İsme göre üye arama çalışmalı."""
        uye_ekle(self.baglanti, "Ahmet Yılmaz", "ahmet@email.com")
        uye_ekle(self.baglanti, "Fatma Kaya", "fatma@email.com")

        sonuclar = uye_ara(self.baglanti, "Ahmet")
        self.assertEqual(len(sonuclar), 1)
        self.assertEqual(sonuclar[0][1], "Ahmet Yılmaz")

    def test_uye_listeleme(self):
        """Tüm üyeler listelenebilmeli."""
        uye_ekle(self.baglanti, "Üye 1", "uye1@email.com")
        uye_ekle(self.baglanti, "Üye 2", "uye2@email.com")
        uye_ekle(self.baglanti, "Üye 3", "uye3@email.com")

        liste = uyeleri_listele(self.baglanti)
        self.assertEqual(len(liste), 3)


class TestOduncIslemleri(unittest.TestCase):
    """Ödünç alma ve iade işlemlerini test eden sınıf."""

    def setUp(self):
        """Test için bir üye ve bir kitap hazırla."""
        self.baglanti = sqlite3.connect(":memory:")
        self.baglanti.execute("PRAGMA foreign_keys = ON")
        tablolari_olustur(self.baglanti)

        # Test verisi: 1 kitap, 1 üye
        self.kitap_id = kitap_ekle(
            self.baglanti, "978-TEST-001", "Test Kitabı", "Test Yazar", kopya_sayisi=2
        )
        self.uye_id = uye_ekle(self.baglanti, "Test Üye", "test@kutuphane.com")

    def tearDown(self):
        self.baglanti.close()

    def test_odunc_verme(self):
        """Kitap başarıyla ödünç verilebilmeli."""
        odunc_id = kitap_odunc_ver(self.baglanti, self.uye_id, self.kitap_id)
        self.assertIsNotNone(odunc_id)

    def test_odunc_sonrasi_musait_kopya_azalir(self):
        """Ödünç verilince müsait kopya azalmalı."""
        kitap_odunc_ver(self.baglanti, self.uye_id, self.kitap_id)

        cursor = self.baglanti.cursor()
        cursor.execute("SELECT musait_kopya FROM kitaplar WHERE id = ?", (self.kitap_id,))
        musait = cursor.fetchone()[0]
        self.assertEqual(musait, 1)  # 2'den 1'e düşmeli

    def test_musait_olmayan_kitap_odunc_verilemez(self):
        """Müsait kopyası olmayan kitap ödünç verilemez."""
        # İkinci üye oluştur
        uye_id_2 = uye_ekle(self.baglanti, "İkinci Üye", "ikinci@email.com")

        # Her iki kopyayı da ver
        kitap_odunc_ver(self.baglanti, self.uye_id, self.kitap_id)
        kitap_odunc_ver(self.baglanti, uye_id_2, self.kitap_id)

        # Üçüncü ödünç girişimi başarısız olmalı
        uye_id_3 = uye_ekle(self.baglanti, "Üçüncü Üye", "ucuncu@email.com")
        sonuc = kitap_odunc_ver(self.baglanti, uye_id_3, self.kitap_id)
        self.assertIsNone(sonuc)

    def test_iade_sonrasi_musait_kopya_artar(self):
        """İade edilince müsait kopya artmalı."""
        odunc_id = kitap_odunc_ver(self.baglanti, self.uye_id, self.kitap_id)
        kitap_iade_al(self.baglanti, odunc_id)

        cursor = self.baglanti.cursor()
        cursor.execute("SELECT musait_kopya FROM kitaplar WHERE id = ?", (self.kitap_id,))
        musait = cursor.fetchone()[0]
        self.assertEqual(musait, 2)  # Tekrar 2 olmalı

    def test_aktif_odunc_listelenir(self):
        """Ödünç verilen kitap aktif listesinde görünmeli."""
        kitap_odunc_ver(self.baglanti, self.uye_id, self.kitap_id)
        aktif = aktif_oduncleri_listele(self.baglanti)
        self.assertEqual(len(aktif), 1)

    def test_iade_sonrasi_aktif_listede_gozukmez(self):
        """İade edilen kitap aktif listesinde görünmemeli."""
        odunc_id = kitap_odunc_ver(self.baglanti, self.uye_id, self.kitap_id)
        kitap_iade_al(self.baglanti, odunc_id)

        aktif = aktif_oduncleri_listele(self.baglanti)
        self.assertEqual(len(aktif), 0)


if __name__ == "__main__":
    # Testleri çalıştır ve sonuçları göster
    print("🧪 Testler çalıştırılıyor...\n")
    unittest.main(verbosity=2)
