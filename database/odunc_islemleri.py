"""
odunc_islemleri.py - Ödünç Alma / İade İşlemleri

Bu modül kütüphanenin en kritik işlevlerini yönetir:
- Kitap ödünç verme
- Kitap iade alma
- Gecikmiş kitapları listeleme
- Aktif ödünçleri görüntüleme

Öğrenilen konular: SQL JOIN, DATE fonksiyonları, IS NULL, CASE WHEN
"""

from datetime import date, timedelta


def kitap_odunc_ver(baglanti, uye_id, kitap_id, gun_sayisi=14):
    """
    Bir üyeye kitap ödünç verir.

    Args:
        baglanti  : Veritabanı bağlantısı
        uye_id    : Kitabı alacak üyenin ID'si
        kitap_id  : Ödünç verilecek kitabın ID'si
        gun_sayisi: Kaç gün için ödünç veriliyor (varsayılan: 14 gün)

    Returns:
        int: Ödünç alma kaydının ID'si, hata durumunda None
    """
    cursor = baglanti.cursor()

    # 1. ÜYE KONTROLÜ
    cursor.execute("SELECT ad_soyad FROM uyeler WHERE id = ?", (uye_id,))
    uye = cursor.fetchone()
    if not uye:
        print(f"❌ ID: {uye_id} olan üye bulunamadı.")
        return None

    # 2. KİTAP VE MÜSAİTLİK KONTROLÜ
    cursor.execute("SELECT baslik, musait_kopya FROM kitaplar WHERE id = ?", (kitap_id,))
    kitap = cursor.fetchone()
    if not kitap:
        print(f"❌ ID: {kitap_id} olan kitap bulunamadı.")
        return None

    baslik, musait_kopya = kitap
    if musait_kopya <= 0:
        print(f"❌ '{baslik}' kitabının müsait kopyası kalmadı.")
        return None

    # 3. ÖDÜNÇ KAYDI OLUŞTUR
    bugun = date.today()
    beklenen_iade = bugun + timedelta(days=gun_sayisi)

    cursor.execute("""
        INSERT INTO odunc_alma (uye_id, kitap_id, odunc_tarihi, beklenen_iade)
        VALUES (?, ?, ?, ?)
    """, (uye_id, kitap_id, bugun.isoformat(), beklenen_iade.isoformat()))

    odunc_id = cursor.lastrowid

    # 4. MÜSAİT KOPYA SAYISINI AZALT
    cursor.execute("""
        UPDATE kitaplar SET musait_kopya = musait_kopya - 1 WHERE id = ?
    """, (kitap_id,))

    baglanti.commit()

    print(f"✅ '{baslik}' kitabı '{uye[0]}' üyesine verildi.")
    print(f"   📅 Alınma: {bugun}  |  Son iade: {beklenen_iade}")
    print(f"   🔖 Ödünç No: {odunc_id}")
    return odunc_id


def kitap_iade_al(baglanti, odunc_id):
    """
    Ödünç verilen bir kitabı iade alır.

    Args:
        baglanti : Veritabanı bağlantısı
        odunc_id : Ödünç alma kaydının ID'si

    Returns:
        bool: Başarılı ise True
    """
    cursor = baglanti.cursor()

    cursor.execute("""
        SELECT o.id, u.ad_soyad, k.baslik,
               o.odunc_tarihi, o.beklenen_iade, o.iade_tarihi, o.kitap_id
        FROM odunc_alma o
        INNER JOIN uyeler   u ON o.uye_id   = u.id
        INNER JOIN kitaplar k ON o.kitap_id = k.id
        WHERE o.id = ?
    """, (odunc_id,))

    kayit = cursor.fetchone()
    if not kayit:
        print(f"❌ ID: {odunc_id} olan ödünç kaydı bulunamadı.")
        return False

    _, ad_soyad, baslik, odunc_tarihi, beklenen_iade, iade_tarihi, kitap_id = kayit

    if iade_tarihi is not None:
        print(f"⚠️  Bu kitap zaten {iade_tarihi} tarihinde iade edilmiş.")
        return False

    bugun = date.today()
    cursor.execute("UPDATE odunc_alma SET iade_tarihi = ? WHERE id = ?",
                   (bugun.isoformat(), odunc_id))
    cursor.execute("UPDATE kitaplar SET musait_kopya = musait_kopya + 1 WHERE id = ?",
                   (kitap_id,))
    baglanti.commit()

    beklenen = date.fromisoformat(beklenen_iade)
    if bugun > beklenen:
        gec_gun = (bugun - beklenen).days
        print(f"✅ '{baslik}' iade alındı. ⚠️  {gec_gun} gün geç!")
    else:
        print(f"✅ '{baslik}' kitabı zamanında iade edildi.")
    print(f"   👤 Üye: {ad_soyad}  |  📅 İade: {bugun}")
    return True


def aktif_oduncleri_listele(baglanti):
    """
    Şu an ödünçte olan tüm kitapları listeler.
    iade_tarihi IS NULL = henüz iade edilmemiş.

    Returns:
        list: Aktif ödünç kayıtlarının listesi
    """
    cursor = baglanti.cursor()
    cursor.execute("""
        SELECT
            o.id            AS odunc_no,
            u.ad_soyad      AS uye,
            k.baslik        AS kitap,
            k.yazar         AS yazar,
            o.odunc_tarihi  AS alinma_tarihi,
            o.beklenen_iade AS son_iade,
            CASE
                WHEN DATE('now') > o.beklenen_iade
                    THEN '⚠️ GECİKMİŞ: ' ||
                         CAST(CAST(JULIANDAY('now') - JULIANDAY(o.beklenen_iade) AS INTEGER) AS TEXT) || ' gün'
                ELSE CAST(CAST(JULIANDAY(o.beklenen_iade) - JULIANDAY('now') AS INTEGER) AS TEXT) || ' gün kaldı'
            END AS durum
        FROM odunc_alma o
        INNER JOIN uyeler   u ON o.uye_id   = u.id
        INNER JOIN kitaplar k ON o.kitap_id = k.id
        WHERE o.iade_tarihi IS NULL
        ORDER BY o.beklenen_iade ASC
    """)
    return cursor.fetchall()


def gecikimis_oduncleri_listele(baglanti):
    """
    Son iade tarihi geçmiş ama hâlâ iade edilmemiş kitapları bulur.

    Returns:
        list: Gecikmiş ödünç listesi
    """
    cursor = baglanti.cursor()
    cursor.execute("""
        SELECT
            o.id                                                                    AS odunc_no,
            u.ad_soyad                                                              AS uye,
            u.email                                                                 AS email,
            k.baslik                                                                AS kitap,
            o.beklenen_iade                                                         AS son_iade,
            CAST(JULIANDAY('now') - JULIANDAY(o.beklenen_iade) AS INTEGER)         AS gec_gun_sayisi
        FROM odunc_alma o
        INNER JOIN uyeler   u ON o.uye_id   = u.id
        INNER JOIN kitaplar k ON o.kitap_id = k.id
        WHERE o.iade_tarihi IS NULL
          AND DATE('now') > o.beklenen_iade
        ORDER BY gec_gun_sayisi DESC
    """)
    return cursor.fetchall()


def istatistik_getir(baglanti):
    """
    Kütüphane genel istatistiklerini döndürür.
    GROUP BY ve COUNT/SUM gibi aggregate fonksiyonları kullanır.

    Returns:
        dict: İstatistik verileri
    """
    cursor = baglanti.cursor()
    istatistikler = {}

    cursor.execute("SELECT COUNT(*), SUM(kopya_sayisi) FROM kitaplar")
    sonuc = cursor.fetchone()
    istatistikler["toplam_baslik"] = sonuc[0]
    istatistikler["toplam_kopya"] = sonuc[1] or 0

    cursor.execute("SELECT COUNT(*) FROM uyeler")
    istatistikler["toplam_uye"] = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM odunc_alma WHERE iade_tarihi IS NULL")
    istatistikler["aktif_odunc"] = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COUNT(*) FROM odunc_alma
        WHERE iade_tarihi IS NULL AND DATE('now') > beklenen_iade
    """)
    istatistikler["gecikimis"] = cursor.fetchone()[0]

    # En çok ödünç alınan kitaplar — GROUP BY örneği
    cursor.execute("""
        SELECT k.baslik, COUNT(*) AS odunc_sayisi
        FROM odunc_alma o
        INNER JOIN kitaplar k ON o.kitap_id = k.id
        GROUP BY k.id, k.baslik
        ORDER BY odunc_sayisi DESC
        LIMIT 5
    """)
    istatistikler["populer_kitaplar"] = cursor.fetchall()

    return istatistikler
