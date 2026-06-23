"""
uye_islemleri.py - Üyeler için CRUD İşlemleri

Bu modül kütüphane üye kayıtlarını yönetir.
Öğrenilen konular: SQL sorgulama, email validasyon, JOIN kullanımı
"""


def uye_ekle(baglanti, ad_soyad, email, telefon=None):
    """
    Yeni bir kütüphane üyesi kaydeder.
    
    Args:
        baglanti : Veritabanı bağlantısı
        ad_soyad : Üyenin tam adı
        email    : Üyenin email adresi (benzersiz olmalı)
        telefon  : Telefon numarası (opsiyonel)
    
    Returns:
        int: Eklenen üyenin ID'si, hata durumunda None
    """
    try:
        cursor = baglanti.cursor()
        
        cursor.execute("""
            INSERT INTO uyeler (ad_soyad, email, telefon)
            VALUES (?, ?, ?)
        """, (ad_soyad, email, telefon))
        
        baglanti.commit()
        uye_id = cursor.lastrowid
        print(f"✅ '{ad_soyad}' üyesi başarıyla kaydedildi. (ID: {uye_id})")
        return uye_id
    
    except Exception as e:
        print(f"❌ Üye eklenemedi: {e}")
        return None


def uyeleri_listele(baglanti):
    """
    Tüm üyeleri listeler.
    
    Returns:
        list: Üye kayıtlarının listesi
    """
    cursor = baglanti.cursor()
    cursor.execute("""
        SELECT id, ad_soyad, email, telefon, kayit_tarihi
        FROM uyeler
        ORDER BY ad_soyad
    """)
    return cursor.fetchall()


def uye_ara(baglanti, arama):
    """
    İsim veya email'e göre üye arar.
    
    Args:
        baglanti : Veritabanı bağlantısı
        arama    : Aranacak isim veya email
    
    Returns:
        list: Eşleşen üyelerin listesi
    """
    cursor = baglanti.cursor()
    arama_terimi = f"%{arama}%"
    
    cursor.execute("""
        SELECT id, ad_soyad, email, telefon
        FROM uyeler
        WHERE ad_soyad LIKE ? OR email LIKE ?
        ORDER BY ad_soyad
    """, (arama_terimi, arama_terimi))
    
    return cursor.fetchall()


def uye_guncelle(baglanti, uye_id, ad_soyad=None, email=None, telefon=None):
    """
    Üye bilgilerini günceller.
    
    Returns:
        bool: Başarılı ise True
    """
    cursor = baglanti.cursor()
    
    alanlar = []
    degerler = []
    
    if ad_soyad is not None:
        alanlar.append("ad_soyad = ?")
        degerler.append(ad_soyad)
    if email is not None:
        alanlar.append("email = ?")
        degerler.append(email)
    if telefon is not None:
        alanlar.append("telefon = ?")
        degerler.append(telefon)
    
    if not alanlar:
        print("⚠️  Güncellenecek alan belirtilmedi.")
        return False
    
    degerler.append(uye_id)
    sorgu = f"UPDATE uyeler SET {', '.join(alanlar)} WHERE id = ?"
    
    cursor.execute(sorgu, degerler)
    baglanti.commit()
    
    if cursor.rowcount > 0:
        print(f"✅ Üye (ID: {uye_id}) güncellendi.")
        return True
    else:
        print(f"⚠️  ID: {uye_id} olan üye bulunamadı.")
        return False


def uye_sil(baglanti, uye_id):
    """
    Üyeyi siler. Aktif ödünç varsa silinemez.
    
    Returns:
        bool: Başarılı ise True
    """
    cursor = baglanti.cursor()
    
    # Aktif ödünç kontrolü
    cursor.execute("""
        SELECT COUNT(*) FROM odunc_alma
        WHERE uye_id = ? AND iade_tarihi IS NULL
    """, (uye_id,))
    
    if cursor.fetchone()[0] > 0:
        print("❌ Bu üyenin iade edilmemiş kitabı var, silinemez.")
        return False
    
    cursor.execute("DELETE FROM uyeler WHERE id = ?", (uye_id,))
    baglanti.commit()
    
    if cursor.rowcount > 0:
        print(f"✅ Üye (ID: {uye_id}) silindi.")
        return True
    else:
        print(f"⚠️  ID: {uye_id} olan üye bulunamadı.")
        return False


def uye_odunc_gecmisi(baglanti, uye_id):
    """
    Bir üyenin tüm ödünç alma geçmişini gösterir.
    JOIN kullanarak kitap ve üye tablolarını birleştirir.
    
    Bu sorgu DataCamp SQL eğitiminde öğrenilen JOIN konseptini kullanır!
    
    Args:
        baglanti : Veritabanı bağlantısı
        uye_id   : Üyenin ID'si
    
    Returns:
        list: Ödünç alma geçmişi
    """
    cursor = baglanti.cursor()
    
    # INNER JOIN: odunc_alma, uyeler ve kitaplar tablolarını birleştiriyor
    cursor.execute("""
        SELECT 
            k.baslik         AS kitap_adi,
            k.yazar          AS yazar,
            o.odunc_tarihi   AS alinma_tarihi,
            o.beklenen_iade  AS son_iade,
            CASE 
                WHEN o.iade_tarihi IS NULL THEN '📚 Hâlâ ödünçte'
                ELSE o.iade_tarihi
            END AS iade_durumu
        FROM odunc_alma o
        INNER JOIN kitaplar k ON o.kitap_id = k.id
        INNER JOIN uyeler   u ON o.uye_id   = u.id
        WHERE o.uye_id = ?
        ORDER BY o.odunc_tarihi DESC
    """, (uye_id,))
    
    return cursor.fetchall()
