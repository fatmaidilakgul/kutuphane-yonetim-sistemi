"""
main.py - Kütüphane Yönetim Sistemi Ana Uygulaması

Geliştirici : Fatma İdil Akgül (240206427@ostimteknik.edu.tr)
Proje       : Kütüphane Yönetim Sistemi — Python + SQL + GitHub
Açıklama    : CLI (Komut Satırı Arayüzü) menüsünü yönetir.
              Kullanıcı buradan tüm işlemlere ulaşabilir.

Çalıştırmak için: python main.py
"""

import sys
import os

# database klasörünü Python yoluna ekle
sys.path.insert(0, os.path.dirname(__file__))

from database.veritabani import veritabanini_baslat
from database.kitap_islemleri import (
    kitap_ekle, kitaplari_listele, kitap_ara,
    kitap_guncelle, kitap_sil
)
from database.uye_islemleri import (
    uye_ekle, uyeleri_listele, uye_ara,
    uye_guncelle, uye_sil, uye_odunc_gecmisi
)
from database.odunc_islemleri import (
    kitap_odunc_ver, kitap_iade_al,
    aktif_oduncleri_listele, gecikimis_oduncleri_listele,
    istatistik_getir
)


# ─────────────────────────────────────────────
# YARDIMCI FONKSIYONLAR
# ─────────────────────────────────────────────

def baslik_yazdir(baslik):
    """Menü başlıklarını güzel bir şekilde yazdırır."""
    print("\n" + "═" * 55)
    print(f"  {baslik}")
    print("═" * 55)


def tablo_yazdir(sutunlar, satirlar, genislikler=None):
    """
    Basit ASCII tablo yazdırıcı.

    Args:
        sutunlar  : Sütun başlıkları listesi
        satirlar  : Veri satırları listesi
        genislikler: Her sütun için genişlik (opsiyonel)
    """
    if not satirlar:
        print("  (Kayıt bulunamadı)")
        return

    # Genişlikleri otomatik hesapla
    if genislikler is None:
        genislikler = [len(str(s)) for s in sutunlar]
        for satir in satirlar:
            for i, hucre in enumerate(satir):
                if i < len(genislikler):
                    genislikler[i] = max(genislikler[i], len(str(hucre) if hucre else ""))

    # Başlık satırı
    baslik = "  " + "  ".join(str(s).ljust(g) for s, g in zip(sutunlar, genislikler))
    print(baslik)
    print("  " + "-" * (sum(genislikler) + 2 * len(genislikler)))

    # Veri satırları
    for satir in satirlar:
        hücreler = []
        for i, hucre in enumerate(satir):
            if i < len(genislikler):
                deger = str(hucre) if hucre is not None else "-"
                hücreler.append(deger.ljust(genislikler[i]))
        print("  " + "  ".join(hücreler))


def giris_al(mesaj, zorunlu=True):
    """Kullanıcıdan giriş alır."""
    while True:
        deger = input(f"  {mesaj}: ").strip()
        if deger or not zorunlu:
            return deger
        print("  ⚠️  Bu alan boş bırakılamaz!")


def sayi_al(mesaj, min_deger=1):
    """Kullanıcıdan sayısal giriş alır."""
    while True:
        try:
            deger = int(input(f"  {mesaj}: ").strip())
            if deger >= min_deger:
                return deger
            print(f"  ⚠️  En az {min_deger} giriniz.")
        except ValueError:
            print("  ⚠️  Lütfen geçerli bir sayı girin.")


# ─────────────────────────────────────────────
# KİTAP MENÜSÜ
# ─────────────────────────────────────────────

def kitap_menusu(baglanti):
    """Kitap yönetimi alt menüsü."""
    while True:
        baslik_yazdir("📚 KİTAP YÖNETİMİ")
        print("  1. Tüm Kitapları Listele")
        print("  2. Müsait Kitapları Listele")
        print("  3. Kitap Ara")
        print("  4. Yeni Kitap Ekle")
        print("  5. Kitap Güncelle")
        print("  6. Kitap Sil")
        print("  0. Ana Menüye Dön")
        print()

        secim = giris_al("Seçiminiz")

        if secim == "1":
            baslik_yazdir("TÜM KİTAPLAR")
            kitaplar = kitaplari_listele(baglanti)
            tablo_yazdir(
                ["ID", "ISBN", "Başlık", "Yazar", "Yıl", "Kopya", "Müsait"],
                kitaplar,
                [4, 18, 28, 20, 6, 7, 7]
            )

        elif secim == "2":
            baslik_yazdir("MÜSAİT KİTAPLAR")
            kitaplar = kitaplari_listele(baglanti, sadece_musait=True)
            tablo_yazdir(
                ["ID", "ISBN", "Başlık", "Yazar", "Yıl", "Kopya", "Müsait"],
                kitaplar,
                [4, 18, 28, 20, 6, 7, 7]
            )

        elif secim == "3":
            terim = giris_al("Arama terimi (başlık veya yazar)")
            sonuclar = kitap_ara(baglanti, terim)
            baslik_yazdir(f"ARAMA SONUÇLARI: '{terim}'")
            tablo_yazdir(
                ["ID", "ISBN", "Başlık", "Yazar", "Yıl", "Müsait"],
                sonuclar,
                [4, 18, 28, 20, 6, 7]
            )

        elif secim == "4":
            baslik_yazdir("YENİ KİTAP EKLE")
            isbn = giris_al("ISBN")
            baslik = giris_al("Başlık")
            yazar = giris_al("Yazar")
            yil_str = giris_al("Yayın Yılı (opsiyonel, boş bırakabilirsiniz)", zorunlu=False)
            yil = int(yil_str) if yil_str.isdigit() else None
            kopya = sayi_al("Kopya Sayısı")
            kitap_ekle(baglanti, isbn, baslik, yazar, yil, kopya)

        elif secim == "5":
            baslik_yazdir("KİTAP GÜNCELLE")
            kitap_id = sayi_al("Güncellenecek Kitap ID")
            print("  (Boş bıraktığınız alanlar değişmez)")
            yeni_baslik = giris_al("Yeni Başlık", zorunlu=False) or None
            yeni_yazar = giris_al("Yeni Yazar", zorunlu=False) or None
            yil_str = giris_al("Yeni Yıl", zorunlu=False)
            yeni_yil = int(yil_str) if yil_str.isdigit() else None
            kitap_guncelle(baglanti, kitap_id, yeni_baslik, yeni_yazar, yeni_yil)

        elif secim == "6":
            baslik_yazdir("KİTAP SİL")
            kitap_id = sayi_al("Silinecek Kitap ID")
            onay = giris_al(f"ID: {kitap_id} olan kitabı silmek istediğinizden emin misiniz? (evet/hayır)")
            if onay.lower() == "evet":
                kitap_sil(baglanti, kitap_id)

        elif secim == "0":
            break
        else:
            print("  ⚠️  Geçersiz seçim, tekrar deneyin.")


# ─────────────────────────────────────────────
# ÜYE MENÜSÜ
# ─────────────────────────────────────────────

def uye_menusu(baglanti):
    """Üye yönetimi alt menüsü."""
    while True:
        baslik_yazdir("👥 ÜYE YÖNETİMİ")
        print("  1. Tüm Üyeleri Listele")
        print("  2. Üye Ara")
        print("  3. Yeni Üye Ekle")
        print("  4. Üye Güncelle")
        print("  5. Üye Sil")
        print("  6. Üye Ödünç Geçmişi")
        print("  0. Ana Menüye Dön")
        print()

        secim = giris_al("Seçiminiz")

        if secim == "1":
            baslik_yazdir("TÜM ÜYELER")
            uyeler = uyeleri_listele(baglanti)
            tablo_yazdir(
                ["ID", "Ad Soyad", "Email", "Telefon", "Kayıt Tarihi"],
                uyeler,
                [4, 20, 28, 15, 12]
            )

        elif secim == "2":
            terim = giris_al("Arama (isim veya email)")
            sonuclar = uye_ara(baglanti, terim)
            baslik_yazdir(f"ARAMA SONUÇLARI: '{terim}'")
            tablo_yazdir(
                ["ID", "Ad Soyad", "Email", "Telefon"],
                sonuclar,
                [4, 20, 28, 15]
            )

        elif secim == "3":
            baslik_yazdir("YENİ ÜYE EKLE")
            ad_soyad = giris_al("Ad Soyad")
            email = giris_al("Email")
            telefon = giris_al("Telefon (opsiyonel)", zorunlu=False) or None
            uye_ekle(baglanti, ad_soyad, email, telefon)

        elif secim == "4":
            baslik_yazdir("ÜYE GÜNCELLE")
            uye_id = sayi_al("Güncellenecek Üye ID")
            print("  (Boş bıraktığınız alanlar değişmez)")
            yeni_ad = giris_al("Yeni Ad Soyad", zorunlu=False) or None
            yeni_email = giris_al("Yeni Email", zorunlu=False) or None
            yeni_tel = giris_al("Yeni Telefon", zorunlu=False) or None
            uye_guncelle(baglanti, uye_id, yeni_ad, yeni_email, yeni_tel)

        elif secim == "5":
            baslik_yazdir("ÜYE SİL")
            uye_id = sayi_al("Silinecek Üye ID")
            onay = giris_al("Silmek istediğinizden emin misiniz? (evet/hayır)")
            if onay.lower() == "evet":
                uye_sil(baglanti, uye_id)

        elif secim == "6":
            baslik_yazdir("ÜYE ÖDÜNÇ GEÇMİŞİ")
            uye_id = sayi_al("Üye ID")
            gecmis = uye_odunc_gecmisi(baglanti, uye_id)
            tablo_yazdir(
                ["Kitap Adı", "Yazar", "Alınma", "Son İade", "Durum"],
                gecmis,
                [28, 18, 12, 12, 20]
            )

        elif secim == "0":
            break
        else:
            print("  ⚠️  Geçersiz seçim.")


# ─────────────────────────────────────────────
# ÖDÜNÇ MENÜSÜ
# ─────────────────────────────────────────────

def odunc_menusu(baglanti):
    """Ödünç alma ve iade işlemleri menüsü."""
    while True:
        baslik_yazdir("🔖 ÖDÜNÇ İŞLEMLERİ")
        print("  1. Kitap Ödünç Ver")
        print("  2. Kitap İade Al")
        print("  3. Aktif Ödünçleri Listele")
        print("  4. Gecikmiş Kitapları Listele")
        print("  0. Ana Menüye Dön")
        print()

        secim = giris_al("Seçiminiz")

        if secim == "1":
            baslik_yazdir("KİTAP ÖDÜNÇ VER")
            uye_id = sayi_al("Üye ID")
            kitap_id = sayi_al("Kitap ID")
            gun = sayi_al("Kaç gün için (varsayılan 14)")
            kitap_odunc_ver(baglanti, uye_id, kitap_id, gun)

        elif secim == "2":
            baslik_yazdir("KİTAP İADE AL")
            odunc_id = sayi_al("Ödünç No (ID)")
            kitap_iade_al(baglanti, odunc_id)

        elif secim == "3":
            baslik_yazdir("AKTİF ÖDÜNÇLER")
            aktif = aktif_oduncleri_listele(baglanti)
            tablo_yazdir(
                ["No", "Üye", "Kitap", "Yazar", "Alınma", "Son İade", "Durum"],
                aktif,
                [4, 15, 25, 16, 12, 12, 22]
            )

        elif secim == "4":
            baslik_yazdir("GECİKMİŞ KİTAPLAR ⚠️")
            gecikimis = gecikimis_oduncleri_listele(baglanti)
            if gecikimis:
                tablo_yazdir(
                    ["No", "Üye", "Email", "Kitap", "Son İade", "Gec Gün"],
                    gecikimis,
                    [4, 15, 25, 22, 12, 8]
                )
            else:
                print("  🎉 Gecikmiş kitap yok!")

        elif secim == "0":
            break
        else:
            print("  ⚠️  Geçersiz seçim.")


# ─────────────────────────────────────────────
# ANA MENÜ
# ─────────────────────────────────────────────

def ana_menu(baglanti):
    """Ana menü döngüsü."""
    while True:
        baslik_yazdir("📖 KÜTÜPHANE YÖNETİM SİSTEMİ")
        print("  1. 📚 Kitap İşlemleri")
        print("  2. 👥 Üye İşlemleri")
        print("  3. 🔖 Ödünç / İade İşlemleri")
        print("  4. 📊 İstatistikler")
        print("  0. 🚪 Çıkış")
        print()

        secim = giris_al("Seçiminiz")

        if secim == "1":
            kitap_menusu(baglanti)

        elif secim == "2":
            uye_menusu(baglanti)

        elif secim == "3":
            odunc_menusu(baglanti)

        elif secim == "4":
            baslik_yazdir("📊 KÜTÜPHANE İSTATİSTİKLERİ")
            istat = istatistik_getir(baglanti)
            print(f"  📚 Toplam Kitap Başlığı : {istat['toplam_baslik']}")
            print(f"  📦 Toplam Kopya Sayısı  : {istat['toplam_kopya']}")
            print(f"  👥 Toplam Üye Sayısı    : {istat['toplam_uye']}")
            print(f"  🔖 Aktif Ödünç          : {istat['aktif_odunc']}")
            print(f"  ⚠️  Gecikmiş Kitap       : {istat['gecikimis']}")
            if istat["populer_kitaplar"]:
                print("\n  🏆 En Çok Ödünç Alınan Kitaplar:")
                for i, (baslik, sayi) in enumerate(istat["populer_kitaplar"], 1):
                    print(f"     {i}. {baslik} ({sayi} kez)")

        elif secim == "0":
            print("\n  👋 Görüşmek üzere!\n")
            break
        else:
            print("  ⚠️  Geçersiz seçim, tekrar deneyin.")


# ─────────────────────────────────────────────
# PROGRAM BAŞLANGIÇ NOKTASI
# ─────────────────────────────────────────────

if __name__ == "__main__":
    print("\n" + "═" * 55)
    print("   📖 Kütüphane Yönetim Sistemi v1.0")
    print("   Geliştirici: Fatma İdil Akgül")
    print("   Python + SQLite | Öğrenci Projesi")
    print("═" * 55)

    # Veritabanını başlat (yoksa oluştur, örnek veriler ekle)
    baglanti = veritabanini_baslat()

    try:
        ana_menu(baglanti)
    finally:
        # Program bittiğinde bağlantıyı kapat
        baglanti.close()
        print("  🔌 Veritabanı bağlantısı kapatıldı.")
