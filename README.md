# Kemoterapi İlaç Genlerinin Sirkadiyen Ritimleri ve Tümörde Saat Bozulmasının Tedavi Zamanlamasına Etkisi

**TÜBİTAK 2204-A Lise Öğrencileri Araştırma Projeleri Yarışması**
Ana alan: Biyoloji · Tematik alan: Genetik ve Biyoteknoloji

Kemoterapi ilaçlarının etkisi ve yan etkileri, ilacın günün hangi saatinde verildiğine göre değişebilir. Bu proje, bir ilacın en güvenli uygulama saatinin hedef ve metabolizma genlerinin 24 saatlik ritimlerinden öngörülüp öngörülemeyeceğini ve tümörlerde biyolojik saatin bozulup bozulmadığını açık verilerle araştırır.

> **Buradaki hiçbir öngörü tıbbi tavsiye değildir.** Kemoterapi zamanlaması yalnızca hekim kararıyla değiştirilebilir.

*English summary: a high-school bioinformatics project testing whether 24-hour rhythms in the target and metabolism genes of 18 chemotherapy drugs can predict safer dosing times, and whether the circadian clock is disrupted in tumours. It uses only public data. Two hypotheses were supported, one was largely unsupported and one was rejected. Nothing here is medical advice.*

## Bulgular

| | Hipotez | Sonuç |
|---|---|---|
| **H1** | İlaç genleri rastgele genlerden daha sık ritmiktir | **Desteklendi.** 12 dokunun 5'inde 1,8–3,1 kat zenginleşme (q < 0,05) |
| **H2** | Öngörülen saatler yayımlanmış kronoterapi değerleriyle örtüşür | **Büyük ölçüde desteklenmedi.** 4 karşılaştırmadan yalnızca 5-FU açık isabet (1,0 saat fark) |
| **H3** | Saat genlerinin örüntüsü tümörde bozulmuştur | **Desteklendi.** 11/11 kanser türünde ΔCCD > 0, 10'unda q < 0,05 (genel p = 6,9 × 10⁻⁵) |
| **H4** | Saat bağlantısının zayıflaması ilaç genlerine özgüdür | **Reddedildi.** Rastgele genlerden ayırt edilemiyor (p = 0,70) |

Negatif kontrolde, test edilen 29 ilaç–doku çiftinin hiçbirinde saat öngörüsü skoru V(t) rastgele gen kümelerinden anlamlı biçimde ayrılmadı. Bu yüzden saat öngörüleri birer bulgu değil, deneyle sınanması gereken hipotezlerdir.

## Şekiller

Tam boyut için şekle tıklayın. Vektörel PDF sürümleri [`3_SEKILLER/vektorel_PDF`](3_SEKILLER/vektorel_PDF/) klasöründedir. Numaralar görsellerin üzerindeki numaralardır; rapordaki numaralama farklıdır.

### Şekil 1. İlaç genleri daha sık ritmiktir (H1)

İlaç genlerinde (mavi) ve genom genelinde (gri) 24 saatlik ritim gösteren gen oranı. Yıldızlı beş dokuda fark anlamlıdır.

<p align="center"><a href="3_SEKILLER/sekil1_zenginlesme.png"><img src="3_SEKILLER/sekil1_zenginlesme.png" alt="Şekil 1: İlaç genleri daha sık ritmiktir (H1)" width="700"></a></p>

### Şekil 2. Yöntemin doğrulanması

Fare karaciğerinde saat genlerinin tepe saatleri. Aktivatör ve baskılayıcı genlerin çoğu, beklendiği gibi kadranın zıt yarılarında toplanır.

<p align="center"><a href="3_SEKILLER/sekil2_saat_faz_haritasi.png"><img src="3_SEKILLER/sekil2_saat_faz_haritasi.png" alt="Şekil 2: Yöntemin doğrulanması" width="560"></a></p>

### Şekil 3. Örnek gen ritimleri

Altı ilaç geninin ölçülen ifadesi (noktalar) ve kosinör eğrisi (mavi). Turuncu çizgi tepe saatini gösterir.

<p align="center"><a href="3_SEKILLER/sekil3_ornek_ritimler.png"><img src="3_SEKILLER/sekil3_ornek_ritimler.png" alt="Şekil 3: Örnek gen ritimleri" width="800"></a></p>

### Şekil 4. Öngörülen uygulama pencereleri (H2)

Üç ilaç için hassasiyet skoru V(t). Yalnızca 5-FU açık isabettir; bu eğriler ilaca özgü bulunmamıştır ve klinik öneri değildir.

<p align="center"><a href="3_SEKILLER/sekil4_zamanlama_penceresi.png"><img src="3_SEKILLER/sekil4_zamanlama_penceresi.png" alt="Şekil 4: Öngörülen uygulama pencereleri (H2)" width="800"></a></p>

### Şekil 5. Tümörde saat bozulması (H3)

On bir kanser türünde ΔCCD. Değer ne kadar büyükse saat örüntüsü tümörde o kadar bozulmuştur. Prostatta fark anlamlı değildir.

<p align="center"><a href="3_SEKILLER/sekil5_dccd.png"><img src="3_SEKILLER/sekil5_dccd.png" alt="Şekil 5: Tümörde saat bozulması (H3)" width="700"></a></p>

### Şekil 6. Saat genlerinin birlikte ifade örüntüsü

Fare referansı, normal insan akciğeri ve akciğer tümörü. Normal dokuda görülen blok yapısı tümörde büyük ölçüde kaybolur.

<p align="center"><a href="3_SEKILLER/sekil6_korelasyon_matrisleri.png"><img src="3_SEKILLER/sekil6_korelasyon_matrisleri.png" alt="Şekil 6: Saat genlerinin birlikte ifade örüntüsü" width="800"></a></p>

### Şekil 7. Zayıflama ilaç genlerine özgü değildir (H4)

Saat bağlantısındaki değişim ilaç genlerinde (mavi) ve rastgele 500 gende (gri) benzerdir (p = 0,70).

<p align="center"><a href="3_SEKILLER/sekil7_baglanti_kaybi.png"><img src="3_SEKILLER/sekil7_baglanti_kaybi.png" alt="Şekil 7: Zayıflama ilaç genlerine özgü değildir (H4)" width="700"></a></p>

## Klasörler

| Klasör | İçerik |
|---|---|
| [`1_RAPOR`](1_RAPOR/) | Proje raporu (Word ve PDF, 19 sayfa) |
| [`2_POSTER`](2_POSTER/) | Poster metni |
| [`3_SEKILLER`](3_SEKILLER/) | 7 şekil (PNG ve vektörel PDF) |
| [`4_EK_BELGELER`](4_EK_BELGELER/) | Sonuç tabloları, sağlamlık kontrolleri, analiz kayıtları |
| [`5_KOD`](5_KOD/) | Analiz kodu (Python) ve öğrenme betikleri |
| [`6_VERI`](6_VERI/) | İlaç–gen paneli (18 ilaç, 88 gen, 115 kayıt), saat genleri, referans matris |
| [`7_ETKILESIMLI_ARAC`](7_ETKILESIMLI_ARAC/) | Sonuçları tarayıcıda gezmek için etkileşimli araç |
| [`8_VIDEO_DERS`](8_VIDEO_DERS/) | 9 bölümlük, yaklaşık 10 dakikalık sesli ders |

Kök dizindeki `00_` dosyaları çalışma notlarıdır: başlangıç rehberi, formüller, çalışma planı ve öğrenme defteri. Bazı satırları projenin önceki aşamalarını anlatır; güncel metin rapordur.

## Yöntem

1. **Ritim analizi:** Farenin 12 organında her gen için 24 saatlik kosinör regresyonu. Ritmik ölçütü: q < 0,05 ve tepe/dip farkı ≥ 1,2 kat.
2. **Zenginleşme:** İlaç genlerinin ritmik olma sıklığı Fisher kesin testiyle genom geneliyle karşılaştırıldı.
3. **Hassasiyet skoru V(t):** Gen ritimleri, genin ilaçtaki rolüne göre (+1 / −1) ağırlıklandırılıp birleştirildi.
4. **ΔCCD:** 12 saat geninin birlikte ifade örüntüsünün tümörde ve normal dokuda referanstan ne kadar saptığı karşılaştırıldı (Shilts ve ark., 2018 yönteminin uyarlaması).
5. **Kontroller:** Rastgele gen kümeleri, örneklem eşitleme, hücre karışımı, ikinci ritim yöntemi ve insan faz verisi.

Formüllerin açıklaması: [`00_FORMULLER.md`](00_FORMULLER.md)

## Kodu çalıştırma

Gerekenler: macOS veya Linux, Python 3.11+, internet bağlantısı. Ham veri depoda yoktur; 1. adım yaklaşık 410 MB indirir.

```bash
git clone https://github.com/mastergodgamer13/Kronoterapi-TUBITAK-projesi.git
cd Kronoterapi-TUBITAK-projesi/5_KOD

# Girdi tablolarını kodun beklediği yere kopyala
mkdir -p data results figures docs
cp ../6_VERI/*.csv data/

./calistir.sh 1 14     # veriyi indirir ve analizin tamamını çalıştırır
./calistir.sh liste    # hangi adımların bittiğini gösterir
```

15. adım raporu Word'e çevirir ve depoda bulunmayan `docs/PROJE_RAPORU.md` dosyasını ister; analiz için gerekli değildir. Adımların ayrıntıları: [`5_KOD/README.md`](5_KOD/README.md)

**Ham veriyi indirmeden hızlı deneme:** hazır kosinör tablosuyla karaciğer sonucunu yeniden hesaplar.

```bash
./calistir.sh kurulum
cp ../4_EK_BELGELER/Ek2_tum_kosinor_sonuclari.tsv.gz results/cosinor_all.tsv.gz
./.venv/bin/python code/ogren_03_esik.py
```

Beklenen sonuç: 85 ilaç geninin 22'si, diğer 20 657 genin 3 290'ı ritmik (olasılık oranı 1,84; p = 0,013).

## Etkileşimli araç ve video ders

Deponun kök dizininde çalıştırın:

```bash
python3 -m http.server 8000
```

- Etkileşimli araç: <http://127.0.0.1:8000/7_ETKILESIMLI_ARAC/>
- Video ders: <http://127.0.0.1:8000/8_VIDEO_DERS/DERS.html>

## Veri kaynakları

| Veri | Kaynak |
|---|---|
| Fare 12 organ sirkadiyen atlası (288 örnek) | GEO [GSE54650](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE54650) |
| İnsan tümör ve normal doku ifadesi (11 kanser türü, 6 145 örnek) | TCGA, [UCSC Xena](https://xenabrowser.net/) |
| İnsan prefrontal korteksi, ölüm saati kayıtlı | GEO [GSE71620](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE71620) |
| Gen sembolü doğrulaması | [HGNC](https://www.genenames.org/) |
| İlaç–gen ilişkisi doğrulaması | [DGIdb](https://dgidb.org/) |

Tüm veriler halka açık ve kimliksizdir. Bu projede insan veya hayvan deneyi yapılmamıştır.

## Sınırlılıklar

- mRNA düzeyi protein etkinliğine eşit değildir.
- V(t) ölçülmüş toksisite değildir ve ilaca özgü olduğu gösterilememiştir.
- Ritimler farede ölçülmüştür; insana çeviri gen düzeyinde yaklaşık 2,5 saat saçılma taşır.
- Atlasta kemik iliği, bağırsak ve periferik sinir dokusu yoktur.

Tam liste ve kaynakça rapordadır.

## Yapay zekâ kullanımı

Projede Claude (Anthropic) kullanılmıştır; analiz kodunu yapay zekâ aracı yazmıştır. Kullanımın kapsamı ve öğrencinin katkısı raporun başındaki *Yapay Zekâ Araçları Kullanım Beyanı*'nda açıklanmıştır.
