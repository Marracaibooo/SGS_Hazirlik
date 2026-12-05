# SGS Hazırlık – plan ve durum

## Kararlar (5 Aralık 2026)

- Ayrı uygulama; SMMM Yeterlilik uygulamasıyla aynı altyapı ve tasarım dili (internetsiz, testler, istatistik, hap bilgi, Anladım/Anlamadım, test sonu özeti).
- Kapsam: sınavın tamamı — alan bilgisi, genel kültür ve yetenek, yabancı dil (İngilizce).
- Soru sayısı: her derse 1.000 → 16 ders, 16.000 soru.
- Önerilen adlar (ilk yüklemeden önce değiştirilebilir): mağaza **Staja Giriş'e Hazırlanıyorum**, ana ekran **SGS Hazırlık**, kimlik `com.sgshazirlik.sorubankasi`. SMMM uygulamasından ayırt edilsin diye farklı ana renk.

## Sınav (kaynaklı)

- 130 soru, 5 seçenekli test. ISMMMO deneme kitapçığına göre süre 165 dakika.
- Yanlış cevaplar doğruları götürmez.
- Bağıl değerlendirme: alan bilgisi, genel kültür ve yetenek, yabancı dil puanları ayrı ayrı normal dağılıma göre (ortalama 50, standart sapma 10) hesaplanır ve ağırlıklandırılır; başarı için 60 ve üzeri.
- Bölümler: Alan bilgisi 100 soru (%80), Genel kültür ve yetenek 20 (%13,33), Yabancı dil 10 (%6,67).

| Bölüm | Konu | Soru |
|---|---|---|
| Alan bilgisi – Muhasebe (58) | Finansal Muhasebe | 18 |
| | Muhasebe Denetimi | 16 |
| | Maliyet Muhasebesi | 8 |
| | Mali Tablolar Analizi | 8 |
| | Muhasebe Standartları | 6 |
| | Muhasebe Bilgi Sistemleri | 1 |
| | Uluslararası Muhasebe Kuruluşları | 1 |
| Alan bilgisi – Hukuk (30) | Meslek Hukuku | 6 |
| | İş ve Sosyal Güvenlik Hukuku | 6 |
| | Vergi Hukuku | 6 |
| | Ticaret Hukuku | 6 |
| | Borçlar Hukuku | 6 |
| Alan bilgisi – Ekonomi ve Maliye (12) | Ekonomi | 6 |
| | Maliye | 6 |
| Genel kültür ve yetenek (20) | Türkçe | 7 |
| | Matematik | 8 |
| | Atatürk İlkeleri ve İnkılap Tarihi | 5 |
| Yabancı dil (10) | İngilizce (Almanca/Fransızca seçilebilir) | 10 |

- 2021 verisi (51.707 aday): 60 puan alanlar alan bilgisinde yaklaşık 47/100 doğru yaptı. Dört yıllık ortalamada en düşük doğru oranları: Ekonomi %25,6, Maliye %29, Muhasebe Standartları %29, Borçlar Hukuku %31,7; en yüksek: Meslek Hukuku %46,7, Finansal Muhasebe %41,2.
- 2026 sınavları: 18 Nisan, 18 Temmuz, 21 Kasım. 2027 takvimi açıklanınca eklenecek.

Kaynaklar: TESMER Staj ve Sınavlara İlişkin Uygulama Yönergesi 2026 (6.1–6.4); Muhasebe ve Denetime Bakış, Mayıs 2023, sayı 69 (Tablo 22); ISMMMO Staja Giriş Deneme Sınavı 7 (Nisan 2023); TÜRMOB 2026 sınav takvimi.

## Uygulama yapısı

- 16 ders (kod): `finansal`, `denetim`, `maliyet`, `analiz`, `standart` (Muhasebe Standartları + Muhasebe Bilgi Sistemleri + Uluslararası Muhasebe Kuruluşları), `meslek`, `isgsh` (İş ve Sosyal Güvenlik Hukuku), `vergi` (Vergi Hukuku), `ticaret`, `borclar`, `ekonomi`, `maliye`, `turkce`, `matematik`, `tarih`, `ingilizce`.
- Her ders 1.000 soru. **Genel deneme:** 20 tam SGS denemesi × 130 soru (165 dk, yanlış götürmez, bölüm ve ders kırılımı, test sonu özeti). Her dersten sınavdaki payı × 20 soru genel denemelere ayrılır (Finansal Muhasebe 360 … Atatürk İlkeleri 100; toplam 2.600); kalan 13.400 soru derslerin konu testleri (20'şer soru, 670 test). 20 deneme seçildi çünkü her dersin kalan sorusu ancak böyle 20'lik testlere tam bölünüyor.
- Puan: doğru sayısı (ceza yok). Genel denemede bölüm doğruları ve "2021'de 60 puan için alan bilgisinde ~47 doğru yetiyordu" referansı; kesin puan tahmini verilmez (bağıl değerlendirme).
- Ders listesi bölümlere göre gruplanır: Muhasebe · Hukuk · Ekonomi ve Maliye · Genel kültür ve yetenek · Yabancı dil.

## Yeniden kullanım ve yeni içerik

| Ders | SMMM bankasından | Yeni gereken (yaklaşık) |
|---|---|---|
| Finansal Muhasebe | finansal 1.000 | SGS düzeyine ayıklama |
| Muhasebe Denetimi | denetim 1.000 | – |
| Maliyet Muhasebesi | maliyet 1.000 | – |
| Mali Tablolar Analizi | fta 1.000 | – |
| Meslek Hukuku | meslek 1.000 | – |
| İş ve Sosyal Güvenlik Hukuku | hukuk: İş 200 + Sosyal Güvenlik 230 | 570 |
| Ticaret Hukuku | hukuk: Ticaret 180 | 820 |
| Borçlar Hukuku | hukuk: Borçlar 200 | 800 |
| Vergi Hukuku | vergi: temel kısım (~600) | 400 |
| Muhasebe Standartları, MBS, Uluslararası Kuruluşlar | finansal kavramlardan az | 950 |
| Ekonomi | – | 1.000 |
| Maliye | – | 1.000 |
| Türkçe | – | 1.000 |
| Matematik | – | 1.000 (sayı üreteci) |
| Atatürk İlkeleri ve İnkılap Tarihi | – | 1.000 |
| İngilizce | – | 1.000 |

Toplam: ~6.700 yeniden kullanım, ~9.300 yeni soru.

## Aşamalar

1. **Altyapı:** proje kopyası, SGS adları ve rengi, 16 ders kaydı, cezasız puanlama, ders listesinin bölümlere göre gruplanması, genel deneme bölümü; SMMM'den gelen 5 ders (finansal, denetim, maliyet, analiz, meslek).
2. **Hukuk:** İş ve SG, Ticaret, Borçlar, Vergi Hukuku 1.000'e tamamlanır.
3. **Muhasebe Standartları-MBS-Kuruluşlar, Ekonomi, Maliye.**
4. **Matematik, Atatürk İlkeleri ve İnkılap Tarihi, Türkçe, İngilizce.**
5. **Bitiriş:** hap bilgiler, sınav analizi, baştan anlatımlar (Batch API), mağaza metinleri ve görselleri, destek sitesi, testler, paket.

## Durum

- **5 Aralık 2026 – 1. aşama tamam.**
  - Kimlik ve görünüm: `com.sgshazirlik.sorubankasi`, ana ekran adı "SGS Hazırlık", lacivert-mavi tema (SMMM pembesinden ayrı); depolama anahtarları `sgs_`.
  - Veri hattı: `tools/sgs/dersler.py` (16 ders kaydı, sınav payları, kitapçık sırası), `tools/sgs/sgs_duzen.py` (her ders: pay × 20 soru tam denemelere, kalanı 20'lik konu testlerine; çakışma takası; harf dengesi; içerik özeti), `tools/sgs/hepsi.py` (üret → düzenle → tam denemeleri kur). Tam denemeler `src/dersler/genel.json` içinde sahte ders `genel` olarak durur.
  - SMMM'den gelen 5 ders hazır: Finansal Muhasebe (32 konu testi), Muhasebe Denetimi (34), Maliyet (42), Mali Tablolar Analizi (42), Meslek Hukuku (44). SGS hap dosyaları `tools/sgs/hap/` (SMMM taktik bölümü çıkarıldı; SGS taktiği kodda).
  - Uygulama: ana ekranda tam denemeler kartı + bölümlere göre dersler + "Hazırlanıyor"; sonuçlar doğru sayısı (ceza yok); tam denemede 165 dk geri sayım, sınav modu varsayılan, bölüm ve ders kırılımı, bağıl değerlendirme notu; "Sınav analizi" sekmesi; derslerde tam deneme bağlantısı. Duman testi 19/19.
  - Önizleme: claude.ai Artifacts sayfasında "SGS Hazırlık" klasöründe "Staja Giriş'e Hazırlanıyorum".
- **5 Aralık 2026 (akşam) – üç platform hazırlığı.** SGS simgesi, açılış ekranı ve Play öne çıkan görseli (lacivert "STAJA GİRİŞ / SGS"); Android ve iOS simge/açılış dosyaları üretildi. Web sürümü (PWA: manifest, simgeler, çevrimdışı önbellek; `netlify.toml`) ve sır gerektirmeyen **Android deneme APK** iş akışı eklendi. Rehber ve README'ye erken sürüm notu kondu; paket: `sgs-hazirlik-proje.zip` (sohbette gönderildi). Mağazaya gönderim içerik tamamlanınca.
- **Sıradaki: 2. aşama (hukuk).** `tools/sgs/sgs_isgsh.py`, `sgs_ticaret.py`, `sgs_borclar.py`: SMMM hukuk bankasındaki ilgili bölümler (`tools/smmm/banka/hukuk_*.txt`, `hukuk_sablon.py`) + yeni SGS bankaları `tools/sgs/banka/<kod>_*.txt` → her biri 1.000 soru; `sgs_vergi.py`: SMMM vergisinin temel kısmı + yeni. Her yeni üretici: `uret()` → (sorular, facts, items), `meta()` → {kAd, tipler, mevzuat}, `GRUPLAR` = [(ad, [bölüm…])]; soru alanları SMMM ile aynı (id, k, konu, tip, s, o, a, e, ref).
- Sonra: 3. aşama (Standartlar-MBS-Kuruluşlar, Ekonomi, Maliye), 4. aşama (Matematik, Atatürk İlkeleri, Türkçe, İngilizce), 5. aşama (bitiriş: hap, analiz, baştan anlatımlar, mağaza, simge ve açılış ekranı, site, rehber, testler, paket).
