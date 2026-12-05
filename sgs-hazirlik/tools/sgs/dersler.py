"""SGS ders kaydı: 16 ders, sınavdaki soru sayıları, bölümler, kaynak ve konu testi grupları.

Dağılım: Muhasebe ve Denetime Bakış (Mayıs 2023, sayı 69) Tablo 22 ve ISMMMO Staja Giriş Deneme Sınavı (Nisan 2023):
130 soru = alan bilgisi 100 + genel kültür ve yetenek 20 + yabancı dil 10. Muhasebe Standartları (6), Muhasebe Bilgi
Sistemleri (1) ve Uluslararası Muhasebe Kuruluşları (1) tek derste toplanır."""
import pathlib
import sys

KOK = pathlib.Path(__file__).resolve().parents[2]
SMMM = KOK / 'tools' / 'smmm'
sys.path.insert(0, str(SMMM))

GENEL = 20          # tam SGS denemesi sayısı (her dersin payı × 20 soru; kalan sorular 20'lik konu testlerine tam bölünür)
SURE = 165          # dakika (ISMMMO deneme kitapçığı)
SORU = 20           # konu testi uzunluğu

BOLUMLER = [
    ('Muhasebe', 'Alan bilgisi'),
    ('Hukuk', 'Alan bilgisi'),
    ('Ekonomi ve Maliye', 'Alan bilgisi'),
    ('Genel kültür ve yetenek', 'Genel kültür ve yetenek'),
    ('Yabancı dil', 'Yabancı dil'),
]
SINAV_BOLUM = {'Alan bilgisi': 100, 'Genel kültür ve yetenek': 20, 'Yabancı dil': 10}

# kaynak: ('smmm', üretici modülü) → SMMM bankasından; ('sgs', modül) → tools/sgs altındaki üretici (yazılacak)
DERSLER = [
    dict(kod='finansal', ad='Finansal Muhasebe', kisa='Finansal Muhasebe', bolum='Muhasebe', sinav=18, kaynak=('smmm', 'finansal')),
    dict(kod='denetim', ad='Muhasebe Denetimi', kisa='Denetim', bolum='Muhasebe', sinav=16, kaynak=('smmm', 'denetim')),
    dict(kod='maliyet', ad='Maliyet Muhasebesi', kisa='Maliyet', bolum='Muhasebe', sinav=8, kaynak=('smmm', 'maliyet')),
    dict(kod='analiz', ad='Mali Tablolar Analizi', kisa='Mali Tablolar Analizi', bolum='Muhasebe', sinav=8, kaynak=('smmm', 'fta')),
    dict(kod='standart', ad='Muhasebe Standartları ve Bilgi Sistemleri', kisa='Standartlar ve MBS', bolum='Muhasebe', sinav=8, kaynak=('sgs', 'standart')),
    dict(kod='meslek', ad='Meslek Hukuku', kisa='Meslek Hukuku', bolum='Hukuk', sinav=6, kaynak=('smmm', 'meslek')),
    dict(kod='isgsh', ad='İş ve Sosyal Güvenlik Hukuku', kisa='İş ve SG Hukuku', bolum='Hukuk', sinav=6, kaynak=('sgs', 'isgsh')),
    dict(kod='vergi', ad='Vergi Hukuku', kisa='Vergi Hukuku', bolum='Hukuk', sinav=6, kaynak=('sgs', 'vergi')),
    dict(kod='ticaret', ad='Ticaret Hukuku', kisa='Ticaret Hukuku', bolum='Hukuk', sinav=6, kaynak=('sgs', 'ticaret')),
    dict(kod='borclar', ad='Borçlar Hukuku', kisa='Borçlar Hukuku', bolum='Hukuk', sinav=6, kaynak=('sgs', 'borclar')),
    dict(kod='ekonomi', ad='Ekonomi', kisa='Ekonomi', bolum='Ekonomi ve Maliye', sinav=6, kaynak=('sgs', 'ekonomi')),
    dict(kod='maliye', ad='Maliye', kisa='Maliye', bolum='Ekonomi ve Maliye', sinav=6, kaynak=('sgs', 'maliye')),
    dict(kod='turkce', ad='Türkçe', kisa='Türkçe', bolum='Genel kültür ve yetenek', sinav=7, kaynak=('sgs', 'turkce')),
    dict(kod='matematik', ad='Matematik', kisa='Matematik', bolum='Genel kültür ve yetenek', sinav=8, kaynak=('sgs', 'matematik')),
    dict(kod='tarih', ad='Atatürk İlkeleri ve İnkılap Tarihi', kisa='Atatürk İlkeleri', bolum='Genel kültür ve yetenek', sinav=5, kaynak=('sgs', 'tarih')),
    dict(kod='ingilizce', ad='İngilizce', kisa='İngilizce', bolum='Yabancı dil', sinav=10, kaynak=('sgs', 'ingilizce')),
]
DERS = {d['kod']: d for d in DERSLER}
for _i, _d in enumerate(DERSLER, 1):
    _d['sira_no'] = _i
assert sum(d['sinav'] for d in DERSLER) == 130
assert all(sum(d['sinav'] for d in DERSLER if dict(BOLUMLER)[d['bolum']] == b) == n for b, n in SINAV_BOLUM.items())

# Tam denemede kitapçık sırası (ISMMMO deneme kitapçığındaki dizilişe göre): önce genel kültür ve dil, sonra alan bilgisi
KITAPCIK = ['turkce', 'matematik', 'tarih', 'ingilizce', 'finansal', 'standart', 'maliyet', 'analiz', 'denetim',
            'ekonomi', 'maliye', 'meslek', 'isgsh', 'vergi', 'ticaret', 'borclar']
assert sorted(KITAPCIK) == sorted(DERS)

# 2018–2021 SGS'lerinde dört yıllık ortalama doğru oranı (Muhasebe ve Denetime Bakış, Mayıs 2023)
BASARI = {'ekonomi': 25.6, 'standart': 29.05, 'maliye': 28.97, 'borclar': 31.69, 'finansal': 41.24, 'meslek': 46.69,
          'ticaret': 34.59}


def gruplar(kod):
    """Konu testi grupları (çalışma sırası, gösterim adı, kapsadığı bölüm adları)."""
    import duzen as smmm_duzen
    kaynak = DERS[kod]['kaynak']
    if kaynak[0] == 'smmm':
        return smmm_duzen.GRUPLAR[kaynak[1]]
    import importlib
    return importlib.import_module(f'sgs_{kod}').GRUPLAR
