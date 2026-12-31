# TÜBİTAK 2204-A — Kronoterapi Projesi

**Proje Adı:** Kemoterapi İlaç Genlerinin Sirkadiyen Ritimleri ve Tümörde Saat
Bozulmasının Tedavi Zamanlamasına Etkisi

**Ana Alan:** Biyoloji  **Tematik Alan:** Genetik ve Biyoteknoloji

**Son başvuru:** 4 Ocak 2027, 17:30 — TYBS üzerinden (https://tybs.tubitak.gov.tr/)

---

## Klasörde ne var

| Klasör | İçerik | Nerede kullanılır |
|---|---|---|
| **1_RAPOR** | `PROJE_RAPORU.docx` — TÜBİTAK biçiminde, şekiller gömülü | **Başvuruda yüklenecek ana belge** |
| | `PROJE_RAPORU_onizleme.pdf` — sayfa sayısını görmek için | kontrol |
| | `PROJE_RAPORU_kaynak_metin.md` — düzenlemesi kolay metin | sen değiştireceksen |
| **2_POSTER** | `POSTER_METNI.md` — zorunlu başlıklarla hazır bloklar + tasarım notları | poster tasarımı |
| **3_SEKILLER** | 7 şekil, PNG (300 dpi) + vektörel PDF | rapor ve poster |
| **4_EK_BELGELER** | Rapora sığmayan tablolar | **EK BELGELER kısmına yüklenecek** |
| **5_KOD** | Analizin tamamı + `calistir.sh` | jüri sorarsa, yeniden üretim |
| **6_VERI** | İlaç–gen paneli, saat genleri, referans matris | girdi dosyaları |

Ham veri (410 MB) burada **yok** — `5_KOD/calistir.sh` ilk adımda kendisi
indiriyor. Kaynaklar: GEO GSE54650 ve UCSC Xena, ikisi de halka açık.

---

## Raporun durumu — TÜBİTAK kurallarına göre

| Kural | Sınır | Durum |
|---|---|---|
| Başlık | 15 kelime | 12 ✅ |
| Özet | 150–250 kelime | 159 ✅ |
| Anahtar kelime | 5 | 5 ✅ |
| Sayfa | 20 | **19 ⚠ sınıra yakın** |
| Yazı tipi | Times New Roman 12 pt | ✅ |
| Kenar boşluk | 2,5 cm (dört yan) | ✅ |
| Satır aralığı / hizalama | tek / iki yana yaslı | ✅ |
| Kaynaklar | APA | ✅ (13 kaynak) |
| Zorunlu bölümler | Amaç, İş-Zaman Çizelgesi, Öneriler | ✅ |
| Yapay Zekâ Beyanı | zorunlu | ⚠ **senin doldurman gerekiyor** |
| Etik kurul onayı | — | gerekmiyor (yalnızca halka açık, kimliksiz veri) |

> **19/20 sayfa.** Bir şey eklersen taşar. Yer açman gerekirse önce Ek
> listesini veya Tablo 9'u kısalt.

---

## Dört hipotez, dört sonuç

| | Hipotez | Sonuç |
|---|---|---|
| **H1** | İlaç genleri daha sık ritmiktir | ✅ 5 dokuda 1,8–3,1 kat (q < 0,05); iskelet kasında yok — iç kontrol tuttu |
| **H2** | Öngörüler literatürle örtüşür | ⚠ Büyük ölçüde desteklenmedi — 4 çapadan yalnızca 5-FU açık isabet (1,0 sa) |
| **H3** | Tümörde saat bozuktur | ✅ 11/11 kanserde ΔCCD > 0, p = 6,9 × 10⁻⁵ |
| **H4** | Bozulma ilaç genlerine özgüdür | ❌ Reddedildi — arka plandan ayırt edilemiyor (p = 0,70) |

---

## Jüri karşısında en güçlü üç nokta

1. **H4'ü kendi kontrolünle çürütmen.** Arka plan kontrolü koymasaydın
   "7/11 kohortta anlamlı, p = 0,021" diye yanıltıcı bir sonuç
   bildirecektin. Kontrolü koydun, hipotezin düştü, bunu rapor ettin.

2. **DPYD'nin ritmik çıkmaması.** 5-FU kronoterapisinin ders kitabı
   gerekçesi olan gen, senin verinde karaciğerde ritmik değil
   (1,03 kat, q = 0,63 — ham p bile 0,51). Beklediğini bulamayıp yine de
   bildirmek bilimsel dürüstlüğün somut kanıtıdır.

3. **Tavan etkisi hipotezi ve onun anlamsız çıkan testi.** PRAD'ın istisna
   olmasını açıklamak için "bozulacak yer" ölçütünü tanımladın,
   r = +0,57 buldun, ama p = 0,068 — ve bunu "hipotez, gösterilmiş açıklama
   değil" diye yazdın.

---

## Hazırlanman gereken sorular

- Kosinörde periyodu neden 24'e sabitledin?
- Neden `atan2`, `arctan` değil?
- Neden Benjamini-Hochberg, Bonferroni değil?
- Neden 1,2 kat eşiği? Eşiği değiştirsen H1 hâlâ anlamlı çıkar mı?
- ΔCCD neden Öklid uzaklığı? Başka ölçü kullansan ne değişirdi?
- Permütasyon p'sinde neden (b+1)/(m+1)?
- Fareden insana çeviriyi neden (CT − 5) yaptın?
- Neden arka plan kontrolü koydun? Koymasaydın ne bildirecektin?
- İskelet kasında saat çalışıyor mu? (Evet — ama çıktı programı dar.)

Cevapları `5_KOD/code/ogren_01_kosinor.py` ve `ogren_02_ccd.py` içinde
`SORU` olarak işaretli.

---

## Sıradaki adımların

1. **Yapay Zekâ Beyanı'nı doldur.** Raporun en başında, "İnsan müdahalesi"
   alanı boş. Rehberin 2.3. bölümü projenin öğrenci tarafından yapılmasını
   şart koşuyor; beyanın gerçeği yansıtmaması etik ihlalidir.
2. **Kodu kendin çalıştır ve anla.** `cd` ile proje klasörüne gir, sonra:
   ```
   ./calistir.sh liste
   ./calistir.sh kosinor Dbp Liver
   ./calistir.sh ccd LUSC
   ```
3. **ARBİS kaydını yap** (sen ve varsa danışmanın).
4. **Poster boyutunu bölge koordinatörlüğünden teyit et** — rehber
   belirtmiyor, A0 varsayımdır.

---

## Analizi yeniden çalıştırmak

> **Günlük çalışmanı `~/tubitak-kronoterapi` klasöründe yap.** Desktop’taki
> `5_KOD` yalnızca teslim/yedek kopyasıdır; yanında ham veri olmadığı için
> `./calistir.sh liste` orada her adımı `[yok]` gösterir.

```
cd 5_KOD
./calistir.sh            # hepsi (veriyi de indirir)
./calistir.sh liste      # hangi adım bitmiş
./calistir.sh 3 7        # aradan bir bölüm
```

Python ortamını kendisi kurar. İlk çalıştırma ~410 MB indirir.

---

## GÜNCELLEME — 12 Aralık 2026: yedi ek analiz

Projeye yedi sağlamlık/genişletme analizi eklendi. Üçü mevcut bulguları
**değiştirdi**:

| # | Analiz | Sonuç |
|---|---|---|
| 1 | ΔCCD örneklem yanlılığı (`10_saglamlik.py`) | ✅ H3 **güçlendi** — tümörler normal sayısına indirilince 11/11 hâlâ pozitif, değerler +0,113 **büyüdü**. Yanlılık bulgunun aleyhine çalışıyor. |
| 2 | V(t) negatif kontrolü (`11_negatif_kontrol.py`) | ❌ **H2 daha da zayıfladı** — 29 ilaç–doku çiftinin hiçbiri eşleştirilmiş rastgele kümelerden ayrılmıyor. V(t) ilaca özgü değil. |
| 3 | Kronoterapi adaylığı sıralaması (`12_ilac_siralamasi.py`) | Yeni çıktı: sisplatin/böbrek (0,855), doksorubisin/kalp (0,611), 5-FU/karaciğer (0,526) |
| 4 | Güç analizi (`10_saglamlik.py`) | Tavan etkisi testinin gücü %45; %80 için 22 kohort gerekir |
| 5 | İkinci ritim yöntemi (`13_jtk_capraz.py`) | ⚠️ H1'in **yönü** sağlam (5 dokunun 4'ü), **kat değerleri** uyuşmuyor (r = +0,32) |
| 6 | Hücre karışımı (`10_saglamlik.py`) | ✅ Bağışıklık/stroma farkı ile ΔCCD arasında ilişki yok |
| 7 | İnsan faz verisi (`14_insan_faz.py`) | GSE71620 (ölüm saati kayıtlı insan korteksi) ile tür çevirisi sınanıyor |

### Jüri karşısında en güçlü iki nokta artık bunlar

**1. Negatif kontrolün kendi öngörülerini çürütmesi.** H4'te işe yarayan arka
plan kontrolünü V(t)'ye de taşıdın ve bu kez **kendi ana çıktını** çürüttü.
Tablo 6'daki saat öngörüleri artık bir bulgu değil, hipotez listesi. Bunu
söylemek, ezberden rapor sunan bir projeden ayıran şey.

**2. Yanlılığın yönünü göstermek.** "502 tümör vs 51 normal karşılaştırmışsın"
itirazına cevabın hazır: yanlılık ΔCCD'yi *küçültüyor*, büyütmüyor — ve bunu
alt-örnekleme ile gösterdin.

### Rapor durumu

- **19/20 sayfa** (1 sayfa pay). Bir şey eklersen taşar.
- Tablo 9'un eski hâli (pay/ΔCCD) ve JTK karşılaştırması **Ek 5**'e taşındı.
- Şekil listesi tablosu kaldırıldı (şekiller zaten açıklamalarıyla gömülü).

### Hâlâ senin yapman gereken

Yapay Zekâ Beyanı'ndaki **"İnsan müdahalesi"** alanı boş. `00_CALISMA_PLANI.docx`
içindeki bloklar bu alanı dolduracak somut işleri sırayla veriyor.

### GÜNCELLEME — 12 Aralık 2026 (ikinci): çalışma planı yenilendi

`00_BUGUNKU_PLAN.docx` yerini `00_CALISMA_PLANI.docx` aldı. Eskisi, yedi yeni
analiz eklenmeden önce yazılmıştı ve artık yanlış bilgi veriyordu:

- "10 adım" diyordu — hat **15 adım**
- Beyan yenileme komutu `./calistir.sh 10` → **`./calistir.sh 15`**
- Sağlamlık kontrollerini savunacak bloğu yoktu → **yeni BLOK 3**
- Jüri soruları kontrol listesi (16 soru) eklendi
- Kalan gün sayısı ve TYBS yükleme tarihi eklendi

Planı yeniden üretmek için: `./calistir.sh plan`


---

## GÜNCELLEME — 13 Aralık 2026

**Yeni klasör: `7_ETKILESIMLI_ARAC/`**

Sonuçları tarayıcıda gezilebilir hâle getiren tek sayfalık araç. Beş görünüm:
üç boyutlu faz bulutu (27 098 ritmik kayıt), ritim kâşifi, V(t) hesaplayıcı,
tümörde saat, zenginleşme. Nasıl açılacağı klasördeki `OKU.txt` dosyasında
yazıyor — çift tıklamak yetmiyor, küçük bir yerel sunucu gerekiyor.

Yayımlanmış sürüm (yalnızca sana görünür, paylaşmak sana kalmış):
https://claude.ai/artifact/BimLByvRAGWc6tTSaKu3un

**Rapor 20/20 sayfa.** Yöntem bölümünün Yazılım kısmına aracın tanımı
eklendi. Bundan sonra bir şey eklenirse sayfa sınırı aşılır.

**Hâlâ senin doldurman gereken tek alan:** raporun başındaki Yapay Zekâ
Araçları Kullanım Beyanı'nda "İnsan müdahalesi".


---

## ÖĞRENME DEFTERİ — buradan başla

`00_OGRENME_DEFTERI.docx`

Yedi blok, yaklaşık 11 saat. Her blok sonunda bir **DEFTERE YAZ** kutusu
var; o kutulara yazdıkların doğrudan raporun **"İnsan müdahalesi"** alanını
oluşturuyor. Blok 7 o cümleleri birleştirmeyi anlatıyor.

Kural: defterdeki soruları Claude cevaplamıyor. Takıldığın yeri gösterir,
hatanı okur, kavramı anlatır — ama cevabı ve kodu sen yazıyorsun. Yoksa
beyan yalan olur.
