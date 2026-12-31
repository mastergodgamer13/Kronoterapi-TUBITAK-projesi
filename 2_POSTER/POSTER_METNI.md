# POSTER METNİ

Proje Rehberi'nin 3.5. bölümü posterin **araştırmanın başlığı altında özet,
giriş, yöntem, bulgular, sonuç ve tartışma, öneriler ve kaynaklar**
başlıklarını içermesini zorunlu kılmaktadır. Aşağıdaki bloklar bu sırayla
yazılmıştır; doğrudan poster şablonuna aktarılabilir.

Rehberin poster kuralları:

- Başlıklar **hep aynı renkte, aynı yazı tipinde ve aynı büyüklükte** olmalı.
- Yazılar **uzaktan okunacak boyutta** olmalı.
- **Aynı ifade hem grafikle hem tabloyla gösterilmemeli;** hangisi sonucu
  daha iyi anlatıyorsa o seçilmeli.
- Uzun anlatım yerine **şekil ve grafik** kullanılmalı.
- **Her görselin bir başlığı olmalı.**
- En fazla iki farklı yazı tipi kullanılmalı (Times New Roman, Verdana veya
  Calibri önerilmektedir).

---

## BAŞLIK (poster tepesi)

**Kemoterapi İlaç Genlerinin Sirkadiyen Ritimleri ve Tümörde Saat
Bozulmasının Tedavi Zamanlamasına Etkisi**

Alt satır: *Ad Soyad · Okul Adı · Biyoloji / Genetik ve Biyoteknoloji*

---

## ÖZET

Kemoterapi ilaçlarının etkisi ve yan etkileri, ilacın günün hangi saatinde
verildiğine göre değişmektedir. Bu çalışmada, bir ilacın en güvenli uygulama
saatinin, hedef ve metabolizma genlerinin günlük ifade ritimlerinden
öngörülüp öngörülemeyeceği araştırılmıştır. On sekiz ilacın 88 geninden
oluşan panel HGNC ve DGIdb veri tabanlarına karşı doğrulanmış; farenin 12
organından 2 saat aralıkla toplanmış 288 örnekte kosinör regresyonu
uygulanmış; 11 kanser türünden 6 145 insan doku örneğinde saat genlerinin
eş-ifade örüntüsü ölçülmüştür. İlaç genleri dört hedef organda genom
genelinden 1,8–3,1 kat daha sık ritmik bulunmuş; 11 kanser türünün tamamında
saat örüntüsünün tümörde bozulduğu ölçülmüştür.

---

## GİRİŞ

Kemoterapinin temel sorunu **dar terapötik penceredir**: tümörü öldüren doz
sağlıklı dokuya da zarar verir. Pencereyi genişletmenin bir yolu dozu değil
**uygulama saatini** değiştirmektir. Lévi ve arkadaşları (1994) kolorektal
kanserde kronomodüle infüzyonun hem toksisiteyi azalttığını hem yanıtı
artırdığını göstermiştir. Ancak doğru saat yalnızca birkaç ilaç için,
deneme-yanılmayla bilinmektedir.

**Araştırma sorusu:** İlacın en güvenli saati, genlerinin ritimlerinden
öngörülebilir mi?

**Hipotezler**

- **H1** İlaç genleri rastgele genlerden daha sık ritmiktir.
- **H2** Öngörülen saatler yayımlanmış kronoterapi değerleriyle örtüşür.
- **H3** Saat örüntüsü tümörde bozulmuştur.
- **H4** Bu bozulma ilaç genlerine özgüdür.

---

## YÖNTEM

**Veri (tamamı halka açık; deney yapılmamıştır)**

- Fare sirkadiyen atlası — GEO GSE54650: 12 organ × 24 zaman noktası = 288
  örnek
- İnsan tümör/normal — TCGA (UCSC Xena): 11 kohort, 5 536 tümör + 609 normal
- Panel doğrulaması — HGNC (gen sembolü) ve DGIdb (ilaç–gen ilişkisi)

**Analiz adımları**

1. **Kosinör regresyonu:** y(t) = M + A·cos(2π(t−φ)/24). Ritmik ölçütü:
   q < 0,05 **ve** tepe/dip ≥ 1,2 kat. 226 172 gen × doku testi.
2. **Zenginleşme:** Fisher kesin testi, BH-FDR düzeltmesi.
3. **Hassasiyet skoru:** V(t) = ort[w·A·cos(2π(t−φ)/24)]; w = +1 etkiyi
   artıran roller, w = −1 azaltan roller için.
4. **Tümörde saat:** CCD = saat genleri eş-ifade matrisinin fare
   referansından Öklid uzaklığı; ΔCCD = tümör − normal; 1000 permütasyon.
5. **Kontroller:** iskelet kası (iç kontrol), 500 rastgele gen (arka plan),
   alt-örnekleme (örneklem yanlılığı).

---

## BULGULAR

**Yöntem doğrulandı.** Karaciğerde saat geni fazları literatürdeki sırayı
yeniden üretmiştir: *Nr1d1* CT7,0 → *Dbp* CT9,5 → *Per2* CT14,2 → *Arntl*
CT21,7.

**H1 — zenginleşme (Fisher, BH-FDR)**

| Doku | Panel | Genom | OO | q |
|---|---|---|---|---|
| Böbrek | %19,8 | %8,2 | 2,77 | 0,009 |
| Kalp | %13,2 | %4,7 | 3,07 | 0,009 |
| Akciğer | %17,7 | %7,5 | 2,64 | 0,009 |
| Karaciğer | %25,9 | %15,9 | 1,84 | 0,031 |
| **İskelet kası** | **%2,5** | **%3,8** | **0,64** | **0,819** |

**H2 — öngörü ile çapa karşılaştırması**

| İlaç | Model | Çapa | Fark |
|---|---|---|---|
| 5-Florourasil | 03:00 | 04:00 | **1,0 sa** |
| Doksorubisin | 11:30 | 03:00–11:00 | 0,5 sa dışında |
| Sisplatin | CT5,2 | ZT14,0 | 8,8 sa |
| Oksaliplatin | 02:15 | 16:00 | 10,2 sa |

**H3 — tümörde saat bozulması:** 11/11 kohortta ΔCCD > 0, 10'unda q < 0,05;
eşleştirilmiş t testi **p = 6,9 × 10⁻⁵**. En yüksek LUSC (1,79); tek istisna
PRAD (0,01; anlamsız).

**H4 — özgüllük:** Bağlantı kaybı 7/11 kohortta anlamlı (p = 0,021), ancak
500 rastgele genden **ayırt edilemiyor** (panel −0,0268; arka plan −0,0274;
**p = 0,70**).

**Sağlamlık kontrolleri** (posterde küçük bir kutu olarak)

| Kontrol | Sonuç |
|---|---|
| Tümörler normal sayısına indirildi (50×) | 11/11 hâlâ pozitif; değerler **+0,113 büyüdü** |
| Bağışıklık/stroma karışımı ~ ΔCCD | ilişki yok (r = −0,21 ve −0,06) |
| İkinci ritim yöntemi (sıra temelli) | 5 dokunun 4'ü aynı; katlar uyuşmuyor (r = +0,32) |
| V(t) ~ eşleştirilmiş rastgele kümeler | **29 çiftin hiçbiri ayrılmıyor** (ort. z = +0,27) |

**Posterde yer alacak şekiller** (her biri kendi başlığıyla):

- Şekil 1. Karaciğerde saat genlerinin akrofazları — *yöntem doğrulaması*
- Şekil 2. İlaç genlerinin ritimlilik zenginleşmesi (12 doku)
- Şekil 4. Hassasiyet skoru V(t) ve güvenli pencere
- Şekil 5. On bir kanser türünde ΔCCD
- Şekil 7. Bağlantı değişimi: ilaç genleri ve arka plan

> **Tekrar uyarısı:** Yukarıdaki üç tablodan yalnızca **H2 tablosu**
> postere konulmalıdır. H1 ve H3 zaten Şekil 2 ve Şekil 5'te
> gösterilmektedir; rehber aynı ifadenin hem tablo hem grafikle
> verilmesini yasaklamaktadır.

---

## SONUÇ VE TARTIŞMA

**H1 desteklendi.** İlaç genleri, toksisitenin başlıca hedefi olan
organlarda daha sık ritmiktir. İskelet kasında zenginleşme çıkmaması, bunun
istatistiksel bir yapay sonuç olmadığını gösteren iç kontroldür.

**H2 büyük ölçüde desteklenmedi.** Dört çapadan yalnızca 5-FU açık bir
isabettir. Üstelik çapaların kendisi zayıftır (ikisi ampirik rejim
parametresi, biri iki zaman noktasının karşılaştırması, biri doğrulanmamış
hipotez). Bu nedenle bölüm bir **doğrulama değil, keşifsel karşılaştırmadır**.
Uyumsuzluğun nedenleri tür farkı, farklı toksisite bitiş noktası ve az sayıda
gendir.

> **En ağır bulgu — negatif kontrol:** Her ilaç, aynı dokuda aynı sayıda ve
> aynı rol dağılımına sahip 1000 rastgele ritmik gen kümesiyle
> karşılaştırıldığında, 29 çiftin **hiçbirinde** V(t) genliği rastgeleden
> yüksek çıkmadı. Yani ritmik genlerden oluşan *herhangi bir* küme benzer bir
> eğri üretiyor. Saat öngörüleri bu nedenle bir **sonuç değil, sınanması
> gereken hipotez listesidir**.

> **Beklenen çıkmayan bulgu:** 5-FU kronoterapisinin ders kitabı gerekçesi
> olan *Dpyd*, bizim verimizde karaciğerde ritmik değildir (1,03 kat;
> q = 0,63). Öngörü *Dpys*, *Mthfr*, *Slc29a1* ve *Uck2* üzerinden
> gelmektedir.

**H3 güçlü biçimde desteklendi.** 11 kanser türünün tamamında saat örüntüsü
bozulmuştur. Tek istisna olan prostat kanseri, Shilts ve arkadaşlarının
(2018) bulgusuyla örtüşmektedir; **genel sonucun yanı sıra istisnasının da
aynı çıkması bağımsız bir replikasyondur**.

En doğal itiraz örneklem büyüklüğüdür (tümör/normal oranı 7–12 kat). Ancak bu
yanlılık ΔCCD'yi **küçülten** yönde çalışır: tümörler normal sayısına
indirildiğinde 11/11 hâlâ pozitif ve değerler **büyüyor**. Bildirilen ΔCCD
muhafazakârdır.

**H4 reddedildi.** Saat kontrolünün kaybı ilaç genlerine özgü değil,
transkriptom genelinde görülen bir çözülmedir. **Arka plan kontrolü
olmasaydı, anlamlı fakat yanıltıcı bir sonuç bildirilecekti.**

**Sınırlılıklar:** mRNA ≠ protein; **V(t) ilaca özgü değildir** (negatif
kontrol); zenginleşme kat değerleri yönteme duyarlıdır; tür çevirisi ±3 saat
belirsizlik taşır; kemik iliği ve bağırsak verisi yoktur; TCGA örneklerinin
alınma saati bilinmemektedir; tavan etkisi testinin gücü yalnızca %45'tir.

> **Buradaki hiçbir öngörü tıbbi tavsiye değildir.**

---

## ÖNERİLER

1. **Deneysel doğrulama:** Senkronize hücre kültürüne öngörülen saatlerde
   ilaç uygulanıp canlılık ölçülmeli — V(t)'yi doğrudan sınar.
2. **İnsan ritim verisi:** Ruben ve ark. (2018) GTEx fazları eklenirse tür
   çevirisi belirsizliği ortadan kalkar.
3. **Protein düzeyi** eklenmeli.
4. **Ağırlıklar** ±1 yerine gerçek farmakokinetik katsayılarla
   değiştirilmeli.
5. **Eksik dokular** (kemik iliği, bağırsak) tamamlanmalı.
6. **Çapalar önceden kaydedilmeli;** uyum ölçütü analizden önce
   yazılmalıdır.
7. **Arka plan kontrolü baştan tasarlanmalıdır.**

---

## KAYNAKLAR

Lévi, F. ve ark. (1994). *Journal of the National Cancer Institute*,
*86*(21), 1608–1617.

Oda, M. ve ark. (2014). *Molecular Pharmacology*, *85*(5), 715–722.

Ruben, M. D. ve ark. (2018). *Science Translational Medicine*, *10*(458),
eaat8806.

Shilts, J., Chen, G., & Hughey, J. J. (2018). *PeerJ*, *6*, e4327.

Zhang, R. ve ark. (2014). *PNAS*, *111*(45), 16219–16224.

---

## TASARIM NOTLARI

**Yerleşim (A0 dikey, 3 sütun).** Rehber poster boyutu belirtmemektedir;
sergi stant ölçüleri Şekil 3'tedir. A0 (84,1 × 118,9 cm) güvenli bir
varsayımdır, ancak **bölge koordinatörlüğünden teyit alınmalıdır**.

| Sütun | İçerik |
|---|---|
| Sol | ÖZET · GİRİŞ · YÖNTEM (+ akış şeması) |
| Orta | BULGULAR: Şekil 2 (büyük) · H2 tablosu · Şekil 4 |
| Sağ | Şekil 5 · Şekil 7 · SONUÇ VE TARTIŞMA · ÖNERİLER · KAYNAKLAR |

**Punto (A0 için).** Başlık 90–100 pt · bölüm başlıkları 48 pt · gövde
28–32 pt · şekil altyazıları 22 pt · kaynaklar 18 pt. Gövde 28 pt'nin altına
düşerse 2 m'den okunmaz.

**Renk.** Rehber beyaz zemin üzerine siyah, mavi, yeşil veya kırmızı
önermektedir. Şekillerde kullanılan palet: mavi `#257de0`, turuncu
`#f47230`, aqua `#00b894`. Bu palet renk körlüğü ayrımı açısından
doğrulanmıştır. **Vurgu için kırmızı yalnızca bir yerde kullanılmalıdır** —
önerilen yer H4'ün reddi.

**Jüriye anlatırken en güçlü iki nokta**

1. **H4'ün kendi kontrolünle çürütülmesi.** "Anlamlı bir sonuç bulduk ama
   kontrol koyunca kayboldu, bu yüzden hipotezi reddettik" cümlesi, ezbere
   rapordan ayıran şeydir.
2. **DPYD'nin ritmik çıkmaması.** Beklediğini bulamayıp yine de bildirmek,
   bilimsel dürüstlüğün somut kanıtıdır.

**Hazırlanması gereken sorular**

- ΔCCD neden Öklid uzaklığı? Başka uzaklık ölçüsü kullanılsa sonuç değişir
  miydi?
- Neden arka plan kontrolü koydun? Koymasaydın ne bildirecektin?
- Kosinör yerine JTK_CYCLE kullansan ne değişirdi?
- Fareden insana çeviriyi neden (CT − 5) yaptın? Bu varsayım yanlışsa
  hangi sonuçlar etkilenir?
- Neden 1,2 kat eşiği? Eşiği değiştirsen H1 hâlâ anlamlı çıkar mı?
- 11 kohortun tamamında ΔCCD > 0 çıkması, yöntemin yanlı olabileceğini
  düşündürüyor mu? Bunu nasıl dışladın?
