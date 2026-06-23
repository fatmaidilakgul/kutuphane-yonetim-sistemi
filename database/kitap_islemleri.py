"""
kitap_islemleri.py - Kitaplar için CRUD İşlemleri

CRUD = Create (Ekle), Read (Oku/Listele), Update (Güncelle), Delete (Sil)

Bu modül veritabanındaki kitap işlemlerini yönetir.
Öğrenilen konular: SQL INSERT, SELECT, UPDATE, DELETE, parametre bağlama
"""


def kitap_ekle(baglanti, isbn, baslik, yazar, yil=None, kopya_sayisi=1):
    """
    Yeni bir kitap ekler.
    
    Args:
        baglanti: Veritabanı bağlantısı
        isbn     : Benzersiz kitap kodu (örn: "978-975-...")
        baslik   : Kitabın adı
        yazar    : Yazarın adı
        yil      : Yayın yılı (opsiyonel)
        kopya_sayisi: Kaç kopya var (varsayılan: 1)
    
    Returns:
        int: Eklenen kitabın ID'si, hata durumunda None
    """
    try:
        cursor = baglanti.cursor()
        
        # SQL sorgusu: ? işaretleri güvenli parametre bağlama (SQL injection önler)
        cursor.execute("""
            INSERT INTO kitaplar (isbn, baslik, yazar, yil, kopya_sayisi, musait_kopya)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (isbn, baslik, yazar, yil, kopya_sayisi, kopya_sayisi))
        
        baglanti.commit()
        kitap_id = cursor.lastrowid  # Eklenen satırın ID'si
        print(f"✅ '{baslik}' kitabı başarıyla eklendi. (ID: {kitap_id})")
        return kitap_id
    
    except Exception as e:
        # ISBN zaten varsa veya başka bir hata olursa
        print(f"❌ Kitap eklenemedi: {e}")
        return None


def kitaplari_listele(baglanti, sadece_musait=False):
    """
    Tüm kitapları veya sadece müsait olanları listeler.
    
    Args:
        baglanti     : Veritabanı bağlantısı
        sadece_musait: True ise sadece ödünç verilebilir kitapları göster
    
    Returns:
        list: Kitap kayıtlarının listesi
    """
    cursor = baglanti.cursor()
    
    if sadece_musait:
        # Müsait kopyası olan kitaplar
        cursor.execute("""
            SELECT id, isbn, baslik, yazar, yil, kopya_sayisi, musait_kopya
            FROM kitaplar
            WHERE musait_kopya > 0
            ORDER BY baslik
        """)
    else:
        # Tüm kitaplar
        cursor.execute("""
            SELECT id, isbn, baslik, yazar, yil, kopya_sayisi, musait_kopya
            FROM kitaplar
            ORDER BY baslik
        """)
    
    return cursor.fetchall()


def kitap_ara(baglanti, arama_terimi):
    """
    Başlık veya yazar adına göre kitap arar.
    LIKE operatörü: % işareti "herhangi bir karakter" anlamına gelir.
    
    Args:
        baglanti     : Veritabanı bağlantısı
        arama_terimi : Aranacak kelime
    
    Returns:
        list: Eşleşen kitapların listesi
    """
    cursor = baglanti.cursor()
    
    # % arama_terimi % → terimi içeren tüm kayıtlar
    arama = f"%{arama_terimi}%"
    
    cursor.execute("""
        SELECT id, isbn, baslik, yazar, yil, musait_kopya
        FROM kitaplar
        WHERE baslik LIKE ? OR yazar LIKE ?
        ORDER BY baslik
    """, (arama, arama))
    
    return cursor.fetchall()


def kitap_guncelle(baglanti, kitap_id, baslik=None, yazar=None, yil=None):
    """
    Mevcut bir kitabın bilgilerini günceller.
    Sadece belirtilen alanları değiştirir.
    
    Args:
        baglanti : Veritabanı bağlantısı
        kitap_id : Güncellenecek kitabın ID'si
        baslik   : Yeni başlık (None ise değişmez)
        yazar    : Yeni yazar (None ise değişmez)
        yil      : Yeni yıl (None ise değişmez)
    
    Returns:
        bool: Başarılı ise True
    """
    cursor = baglanti.cursor()
    
    # Güncellenecek alanları dinamik olarak belirle
    guncelleme_alanlari = []
    parametreler = []
    
    if baslik is not None:
        guncelleme_alanlari.append("baslik = ?")
        parametreler.append(baslik)
    
    if yazar is not None:
        guncelleme_alanlari.append("yazar = ?")
        parametreler.append(yazar)
    
    if yil is not None:
        guncelleme_alanlari.append("yil = ?")
        parametreler.append(yil)
    
    if not guncelleme_alanlari:
        print("⚠️  Güncellenecek alan belirtilmedi.")
        return False
    
    parametreler.append(kitap_id)  # WHERE koşulu için ID
    
    sorgu = f"UPDATE kitaplar SET {', '.join(guncelleme_alanlari)} WHERE id = ?"
    
    cursor.execute(sorgu, parametreler)
    baglanti.commit()
    
    if cursor.rowcount > 0:
        print(f"✅ Kitap (ID: {kitap_id}) başarıyla güncellendi.")
        return True
    else:
        print(f"⚠️  ID: {kitap_id} olan kitap bulunamadı.")
        return False


def kitap_sil(baglanti, kitap_id):
    """
    Bir kitabı siler. Aktif ödünç verme varsa silme işlemi engellenir.
    
    Args:
        baglanti : Veritabanı bağlantısı
        kitap_id : Silinecek kitabın ID'si
    
    Returns:
        bool: Başarılı ise True
    """
    cursor = baglanti.cursor()
    
    # Önce bu kitap şu an ödünç verilmiş mi kontrol et
    cursor.execute("""
        SELECT COUNT(*) FROM odunc_alma
        WHERE kitap_id = ? AND iade_tarihi IS NULL
    """, (kitap_id,))
    
    aktif_odunc = cursor.fetchone()[0]
    
    if aktif_odunc > 0:
        print(f"❌ Bu kitap şu an {aktif_odunc} kişide ödünçte, silinemez.")
        return False
    
    cursor.execute("DELETE FROM kitaplar WHERE id = ?", (kitap_id,))
    baglanti.commit()
    
    if cursor.rowcount > 0:
        print(f"✅ Kitap (ID: {kitap_id}) silindi.")
        return True
    else:
        print(f"⚠️  ID: {kitap_id} olan kitap bulunamadı.")
        return False


def kitabi_goster(baglanti, kitap_id):
    """
    Belirli bir kitabın tüm detaylarını getirir.
    
    Args:
        baglanti : Veritabanı bağlantısı
        kitap_id : Gösterilecek kitabın ID'si
    
    Returns:
        tuple: Kitap bilgileri veya None
    """
    cursor = baglanti.cursor()
    cursor.execute("""
        SELECT * FROM kitaplar WHERE id = ?
    """, (kitap_id,))
    return cursor.fetchone()
