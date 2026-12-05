"""SGS düzeni.

1) Her dersin 1.000 sorusu ikiye ayrılır: sınavdaki payı × 20 soru tam denemelere (konu ve tip dağılımı korunarak),
   kalanı 20'şer soruluk konu testlerine (bölümler çalışma sırasıyla). Aynı testte ya da aynı denemenin aynı ders
   bloğunda benzer iki soru bulunmaz (SMMM düzenleyicisinin takas iyileştirmesi).
2) 20 tam deneme: her dersin bloğu kitapçık sırasıyla (önce genel kültür ve dil, sonra alan bilgisi), 130 soru;
   doğru cevaplar A–E arasında dengelenir.
Çıktı: src/dersler/<kod>.json (yalnız konu testleri) ve src/dersler/genel.json (tam denemeler, sahte ders 'genel').
Tekrar çalıştırılabilir: her aşamanın kendi tohumu var."""
import collections
import json
import math
import random
import re

from dersler import (BASARI, BOLUMLER, DERS, DERSLER, GENEL, KITAPCIK, KOK, SINAV_BOLUM, SORU, SURE,
                     gruplar as grup_al)
import duzen as S  # tools/smmm/duzen.py: takas iyileştirmesi, sıralama, etiket düzeltme, içerik özeti

DERS_DIR = KOK / 'src' / 'dersler'
HAP_DIR = KOK / 'tools' / 'sgs' / 'hap'
BOLUM_UST = dict(BOLUMLER)


def pay_dagit(T, toplam):
    """Grup başına deneme payı R: R ≡ T (mod 20), 0 ≤ R ≤ T − 20, ΣR = toplam; orantıya en yakın."""
    hedef = [t * toplam / sum(T) for t in T]
    dp = {0: (0.0, [])}
    for t, h in zip(T, hedef):
        yeni = {}
        for s, (c, sec) in dp.items():
            r = t % SORU
            while r <= t - SORU:
                s2, c2 = s + r, c + (r - h) ** 2
                if s2 <= toplam and (s2 not in yeni or c2 < yeni[s2][0]):
                    yeni[s2] = (c2, sec + [r])
                r += SORU
        dp = yeni
    if toplam not in dp:
        raise SystemExit(f'deneme payı dağıtılamadı: gruplar {T}, pay {toplam}')
    return dp[toplam][1]


def harf_dengele(test):
    """Doğru cevapları A–E arasında eşitler (n/5'er; artan birkaç harfe dağılır). Sabit sorulara dokunulmaz."""
    n = len(test)
    ihtiyac = {h: n // 5 + (1 if h < n % 5 else 0) for h in range(5)}
    sabit = [q for q in test if S.sabit_mi(q)]
    oynak = sorted((q for q in test if not S.sabit_mi(q)), key=lambda q: q['id'])
    for q in sabit:
        ihtiyac[q['a']] -= 1
    atanacak = []
    for q in oynak:
        if ihtiyac[q['a']] > 0:
            ihtiyac[q['a']] -= 1
        else:
            atanacak.append(q)
    for q in atanacak:
        en = max(ihtiyac.values())
        adaylar = [h for h in range(5) if ihtiyac[h] == en]
        h = adaylar[q['id'] % len(adaylar)]
        ihtiyac[h] -= 1
        o = q['o']
        o[q['a']], o[h] = o[h], o[q['a']]
        q['a'] = h


TAKTIK = [
    'Yanlış cevaplar doğruları götürmez: **hiçbir soruyu boş bırakma**. Emin olmadığında eleyebildiğin şıkları at, kalanlardan birini işaretle.',
    '130 soru için 165 dakika var: soru başına ortalama **1 dakika 15 saniye**. Takıldığın soruyu işaretleyip geç, sona dön.',
    'Başarı bağıldır: alan bilgisi, genel kültür ve yetenek, yabancı dil puanları ayrı ayrı ortalama 50 ve standart sapma 10 olacak biçimde ölçeklenip ağırlıklandırılır; staja başlamak için **60** gerekir.',
    'Alan bilgisi 100 soruyla puanın büyük kısmını belirler: **58 muhasebe** (finansal 18, denetim 16, maliyet 8, analiz 8, standartlar ve MBS 8), **30 hukuk** (beş dersten 6\'şar), **12 ekonomi ve maliye**.',
    '2021\'de 60 puan alan adaylar alan bilgisinde ortalama yaklaşık **47/100** doğru yaptı; hedefin her bölümde soruların yarısından fazlası olsun.',
]


def hap_oku(kod, gruplar):
    """tools/sgs/hap/<kod>.txt → {genel, g}. SMMM'den gelen derslerde dosya SMMM hap bilgilerinin kopyasıdır;
    "# Sınav taktiği" bölümü SGS'ye göre yeniden yazılmıştır."""
    yol = HAP_DIR / f'{kod}.txt'
    if not yol.exists():
        return None
    adlar = [g[0] for g in gruplar]
    hap = {'genel': [], 'g': [{'m': [], 't': []} for _ in gruplar]}
    hedef = None
    for no, satir in enumerate(yol.read_text(encoding='utf-8').splitlines(), 1):
        s = satir.strip()
        if not s or s.startswith('//'):
            continue
        if s.startswith('## '):
            ad = s[3:].strip()
            if ad not in adlar:
                raise SystemExit(f'{yol.name}:{no}: bilinmeyen grup "{ad}" (geçerli: {", ".join(adlar)})')
            hedef = hap['g'][adlar.index(ad)]
        elif s.startswith('# '):
            hedef = None
        elif s[:2] in ('- ', '+ ', '! '):
            (hap['genel'] if hedef is None else hedef['t' if s[0] == '!' else 'm']).append(s[2:].strip())
        else:
            raise SystemExit(f'{yol.name}:{no}: satır "- ", "+ ", "! ", "# " veya "## " ile başlamalı')
    return hap


def analiz_html(d, gruplar, tsay, T, R):
    ad, pay = d['ad'], d['sinav']
    bas = BASARI.get(d['kod'])
    satir = ''.join(f'<li><b>{g[0]}:</b> {T[i]} soru — {tsay[i]} konu testi, {R[i]} soru tam denemelerde</li>'
                    for i, g in enumerate(gruplar))
    return (f'<h2>Bu ders sınavda</h2>\n<ul>\n<li>SGS\'de {ad} dersinden <b>{pay} soru</b> gelir; 130 sorunun '
            f'%{pay / 130 * 100:.1f}\'i. {BOLUM_UST[d["bolum"]]} bölümünde yer alır.</li>\n'
            + (f'<li>2018–2021 sınavlarında adayların bu konudaki ortalama doğru oranı <b>%{bas:.1f}</b> oldu '
               f'(Muhasebe ve Denetime Bakış, Mayıs 2023).</li>\n' if bas else '')
            + '<li>Yanlış cevaplar doğruları götürmez; puan bağıl hesaplanır ve başarı için 60 gerekir.</li>\n</ul>\n'
            + f'<h2>Soru setinin yapısı</h2>\n<ul>\n{satir}\n<li>Her konu testi tek bölümden 20 soru içerir; '
              f'bölümler çalışma sırasıyla gelir. Tam denemelerdeki sorular konu testlerinde yer almaz.</li>\n</ul>\n')


def ders_duzenle(kod, qs, kaynak_meta):
    d = DERS[kod]
    gruplar = grup_al(kod)
    pay = d['sinav']
    Q = sorted(qs, key=lambda q: q['id'])
    for q in Q:
        q.pop('d', None), q.pop('n', None), q.pop('g', None)
    grup_q = [[q for q in Q if q['k'] in ks] for _, ks in gruplar]
    assert sum(len(g) for g in grup_q) == len(Q), (kod, 'gruplara girmeyen soru var')
    T = [len(g) for g in grup_q]
    R = pay_dagit(T, pay * GENEL)

    yer = {q['id']: i for i, q in enumerate(Q)}
    kutular, tur, kap, havuz = [], [], {}, []
    for g, (qs_g, r) in enumerate(zip(grup_q, R)):
        secilen = S.tabakali_sec(qs_g, r, random.Random(f'sgs-{kod}-sec-{g}'))
        ids = {q['id'] for q in secilen}
        havuz.append(secilen)
        kalan = [q for q in qs_g if q['id'] not in ids]
        for kutu in S.tabakali_dagit(kalan, len(kalan) // SORU):
            kutular.append([yer[q['id']] for q in kutu])
            tur.append('k')
        for k, v in collections.Counter(S.kkey(q) for q in qs_g).items():
            kap[k] = math.ceil(SORU * v / len(qs_g)) + 1
    duz = [q for g in havuz for q in sorted(g, key=lambda q: (S.kkey(q), q['tip'], q['id']))]
    gk = [[] for _ in range(GENEL)]
    for j, q in enumerate(duz):
        gk[j % GENEL].append(yer[q['id']])
    kutular += gk
    tur += ['d'] * GENEL
    grup = [next(g for g, (_, ks) in enumerate(gruplar) if q['k'] in ks) for q in Q]
    Y = S.Yerlesim(Q, kutular, tur, grup, kap, random.Random(f'sgs-{kod}-yer'))
    Y.iyilestir(150 * len(Q))
    cak = Y.cakismalar()

    konu = [[Q[i] for i in Y.kutu[b]] for b in range(len(kutular)) if tur[b] == 'k']
    paylar = [[Q[i] for i in Y.kutu[b]] for b in range(len(kutular)) if tur[b] == 'd']
    assert all(len(t) == SORU for t in konu) and all(len(p) == pay for p in paylar)
    for no, test in enumerate(konu, 1):
        dizi = S.sirala(sorted(test, key=lambda q: q['id']), random.Random(f'sgs-{kod}-sira-{no}'), False)
        harf_dengele(dizi)
        for n, q in enumerate(dizi, 1):
            q['d'], q['n'] = no, n
    konu_q = sorted((q for t in konu for q in t), key=lambda q: (q['d'], q['n']))
    for q in konu_q:
        S.etiket_duzelt(q)
        q['h'] = S.ozet(q)

    tsay = [(T[g] - R[g]) // SORU for g in range(len(gruplar))]
    liste = []
    for g, t in enumerate(tsay):
        for i in range(t):
            liste.append({'d': len(liste) + 1, 't': 'k', 'g': g, 'i': i + 1, 'n': t})
    kt = len(liste)
    meta = {
        'kod': kod, 'ad': d['ad'], 'kisa': d['kisa'], 'bolum': d['bolum'], 'bolumUst': BOLUM_UST[d['bolum']],
        'sinav': pay, 'sira_no': d['sira_no'], 'ceza': 0,
        'soru': len(konu_q), 'toplam': len(Q), 'genelPay': pay * GENEL,
        'deneme': kt, 'konuTest': kt, 'denemeSay': 0, 'testler': liste,
        'gruplar': [{'ad': ad, 'k': ks, 'test': tsay[g], 'soru': T[g] - R[g]} for g, (ad, ks) in enumerate(gruplar)],
        'sira': [k for _, ks in gruplar for k in ks], 'kAd': kaynak_meta.get('kAd', 'bölümler'),
        'tipler': kaynak_meta.get('tipler') or sorted({q['tip'] for q in Q}),
        'mevzuat': kaynak_meta.get('mevzuat', ''),
        'alt': f"{d['bolum']} · sınavda {pay} soru · {kt} konu testi · {len(Q):,} soru".replace(',', '.'),
        'not': (f'{kt} konu testinin her biri tek bölümden 20 soru içerir; bölümler çalışma sırasıyla gelir. '
                f'Bu dersin {pay * GENEL} sorusu ayrıca 20 tam SGS denemesinde ({pay}\'şar soru) yer alır. '
                f'Yanlışlar doğruyu götürmez.'),
        'analiz': analiz_html(d, gruplar, tsay, T, R),
    }
    hap = hap_oku(kod, gruplar)
    if hap:
        hap['genel'] = TAKTIK + [f'{d["ad"]} dersinden sınavda **{pay} soru** gelir.'] + hap['genel']
        meta['hap'] = hap
    (DERS_DIR / f'{kod}.json').write_text(json.dumps({'meta': meta, 'q': konu_q}, ensure_ascii=False,
                                                     separators=(',', ':')), encoding='utf-8')
    harf = max(max(collections.Counter(q['a'] for q in konu_q if q['d'] == t).values()) for t in range(1, kt + 1))
    print(f'{kod:10} {len(Q)} soru · konu testi {kt} ({", ".join(f"{g[0]} {t}" for g, t in zip(gruplar, tsay))})'
          f' · deneme payı {R} · çakışma {len(cak)} · testte en sık harf {harf} · hap {"var" if hap else "yok"}')
    return paylar


GENEL_ANALIZ = """<h2>SGS nasıl bir sınav?</h2>
<ul>
<li><b>130 soru, 5 seçenekli test.</b> Alan bilgisi 100 soru, genel kültür ve yetenek 20 soru (Türkçe 7, Matematik 8, Atatürk İlkeleri ve İnkılap Tarihi 5), yabancı dil 10 soru (İngilizce, Almanca veya Fransızca; başvuruda seçilir).</li>
<li><b>Alan bilgisi dağılımı:</b> Finansal Muhasebe 18, Muhasebe Denetimi 16, Maliyet Muhasebesi 8, Mali Tablolar Analizi 8, Muhasebe Standartları 6, Muhasebe Bilgi Sistemleri 1, Uluslararası Muhasebe Kuruluşları 1; Meslek Hukuku, İş ve Sosyal Güvenlik Hukuku, Vergi Hukuku, Ticaret Hukuku ve Borçlar Hukuku 6'şar; Ekonomi 6, Maliye 6.</li>
<li><b>Süre:</b> 165 dakika; soru başına ortalama 1 dakika 15 saniye.</li>
<li><b>Yanlışlar doğruyu götürmez.</b> Hiçbir soruyu boş bırakma.</li>
<li><b>Bağıl değerlendirme:</b> üç bölümün puanları ayrı ayrı ortalaması 50, standart sapması 10 olacak biçimde hesaplanır ve ağırlıklandırılır. Staja başlamak için en az <b>60</b> gerekir. Aynı doğru oranı farklı sınavlarda farklı puana karşılık gelebilir.</li>
</ul>
<h2>Adaylar nerede zorlanıyor?</h2>
<ul>
<li>2018–2021 sınavlarında en düşük ortalama doğru oranları: Ekonomi %25,6, Maliye %29, Muhasebe Standartları %29, Borçlar Hukuku %31,7. En yükseği Meslek Hukuku (%46,7) ve Finansal Muhasebe (%41,2).</li>
<li>2021'de 60 puan alan adaylar alan bilgisinde ortalama yaklaşık 47/100 doğru yaptı.</li>
</ul>
<h2>Bu uygulamadaki tam denemeler</h2>
<ul>
<li>20 deneme, her biri gerçek sınavın dağılımında; kitapçık sırası önce genel kültür ve dil, sonra alan bilgisi.</li>
<li>Tam denemelerdeki sorular derslerin konu testlerinde tekrar etmez.</li>
<li>Sonuçta bölüm ve ders kırılımı gösterilir; bağıl puan hesaplanamadığı için kesin puan tahmini verilmez.</li>
</ul>
<p class="note">Kaynaklar: TESMER Staj ve Sınavlara İlişkin Uygulama Yönergesi (2026); Muhasebe ve Denetime Bakış, Mayıs 2023, sayı 69; ISMMMO Staja Giriş Deneme Sınavı (2023).</p>
"""


def genel_olustur(paylar):
    """paylar: {kod: [GENEL tane soru listesi]} → src/dersler/genel.json (20 tam deneme)."""
    sorular, bolumler, adlar = [], collections.OrderedDict(), []
    for kod in KITAPCIK:
        if kod in paylar:
            adlar.append(DERS[kod]['ad'])
            bolumler.setdefault(BOLUM_UST[DERS[kod]['bolum']], []).append(DERS[kod]['ad'])
    kimlik = 0
    for g in range(1, GENEL + 1):
        blok = []
        for kod in KITAPCIK:
            if kod not in paylar:
                continue
            dizi = S.sirala(sorted(paylar[kod][g - 1], key=lambda q: q['id']),
                            random.Random(f'sgs-genel-{g}-{kod}'), False)
            for q in dizi:
                x = dict(q)
                x['oid'], x['kod'], x['konuK'] = q['id'], kod, q['k']
                x['k'] = DERS[kod]['ad']
                kimlik += 1
                x['id'] = kimlik
                blok.append(x)
        harf_dengele(blok)
        for n, q in enumerate(blok, 1):
            q['d'], q['n'] = g, n
            q.pop('g', None)
            S.etiket_duzelt(q)
            q['h'] = S.ozet(q)
        sorular += blok
    n = len(sorular) // GENEL
    eksik = [DERS[k]['ad'] for k in KITAPCIK if k not in paylar]
    meta = {
        'kod': 'genel', 'ad': 'Tam SGS denemeleri', 'kisa': 'Tam denemeler', 'bolum': 'Tam denemeler', 'sira_no': 0,
        'ceza': 0, 'sure': SURE, 'genel': True, 'sinav': n,
        'soru': len(sorular), 'deneme': GENEL, 'konuTest': 0, 'denemeSay': GENEL,
        'testler': [{'d': i, 't': 'd', 'i': i} for i in range(1, GENEL + 1)],
        'gruplar': [{'ad': ad, 'k': [ad], 'test': 0, 'soru': sum(1 for q in sorular if q['k'] == ad)} for ad in adlar],
        'sira': adlar, 'kAd': 'dersler', 'bolumler': bolumler, 'bolumSinav': SINAV_BOLUM,
        'tipler': sorted({q['tip'] for q in sorular}),
        'alt': f'{GENEL} deneme × {n} soru · {SURE} dakika · yanlışlar doğruyu götürmez',
        'not': (f'Her deneme gerçek sınavın dağılımında {n} sorudan oluşur ve kitapçık sırasıyla dizilir: önce genel '
                f'kültür ve yetenek, yabancı dil, sonra alan bilgisi. Süre {SURE} dakika. Yanlışlar doğruyu götürmez; '
                f'sonuçta bölüm ve ders kırılımı gösterilir.')
               + (f' Bu sürümde henüz hazır olmayan dersler: {", ".join(eksik)}.' if eksik else ''),
        'hap': {'genel': TAKTIK, 'g': [{'m': [], 't': []} for _ in adlar]},
        'eksik': eksik,
        'past': {DERS[k]['ad']: DERS[k]['sinav'] for k in KITAPCIK}, 'pastN': 130,
        'pastEtiket': 'Gerçek sınavdaki soru sayısı (130)',
        'tipNot': 'Soru tipleri derslere göre değişir: muhasebede kayıt ve hesap, hukukta kavram ve süre soruları ağır basar.',
        'analiz': GENEL_ANALIZ,
    }
    (DERS_DIR / 'genel.json').write_text(json.dumps({'meta': meta, 'q': sorular}, ensure_ascii=False,
                                                    separators=(',', ':')), encoding='utf-8')
    harf = max(max(collections.Counter(q['a'] for q in sorular if q['d'] == t).values()) for t in range(1, GENEL + 1))
    print(f'genel      {GENEL} deneme × {n} soru · en sık harf {harf}/{n}' + (f' · eksik: {", ".join(eksik)}' if eksik else ''))
