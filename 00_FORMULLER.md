# Formül Rehberi — Blok 1'den Blok 7'ye

Bu belge, Öğrenme Defteri'ndeki yedi bloğun içinde geçen **her formülü**
kelimelerle açıklar. Kod yoktur. Her formül için dört şey vardır:

| | |
|---|---|
| **Formül** | sembollerle, bir kutu içinde |
| **Kelimelerle** | formülün ne söylediği, düz Türkçeyle |
| **Neden bu?** | alternatifi neydi, neden onu seçmedik |
| **Projeden** | o formülün bu projede ürettiği gerçek bir sayı |

Jüri sana formülü sormaz; **ne işe yaradığını** sorar. Bu belge o cevabı
hazırlamak içindir.

---

# BLOK 1 — Kosinör regresyonu

Projenin temeli. Rapordaki her akrofaz, her genlik, 3B buluttaki 27 098
noktanın her biri bu bölümdeki formüllerden çıkar.

---

## 1.1 · Kosinör modeli

```
y(t) = M + A · cos( 2π (t − φ) / 24 )
```

**Kelimelerle.** Bir genin ifadesi, gün boyunca bir kosinüs dalgası gibi
davranır. Bu dalgayı üç sayı tam olarak tarif eder: dalganın ortalandığı
seviye (M), tepeyle dip arasındaki mesafenin yarısı (A), ve tepenin
hangi saatte olduğu (φ). `t` ölçümün yapıldığı saattir.

**Neden bu?** Çünkü elimizdeki şey bir zaman serisidir ve sorumuz "bu gen
ritmik mi" sorusudur. En yüksek ölçüme bakmak yetmez: tek bir ölçüm
gürültü olabilir, ve bu yöntem bize sonucun gerçek mi yoksa şans eseri mi
olduğunu söyleyemez. Şekli baştan varsayıp veriye oturtmak, hem gürültüyü
ortalar hem de uyumun iyiliğini ölçmemize izin verir.

**Projeden.** Karaciğerdeki `Dbp` geni için M = 8,77 · A = 1,89 · φ = CT 9,48.

---

## 1.2 · Açısal hız

```
ω = 2π / 24
```

**Kelimelerle.** Saati açıya çevirir. 24 saat, bir tam turdur. Bu yüzden
her saat 15 derecelik bir dönüşe karşılık gelir.

**Neden bu?** Periyodu 24'e **sabitledik**, veriden tahmin etmedik. Fareler
sabit karanlıkta tutulmuş ve sirkadiyen periyot yaklaşık 23,7 saattir.
Periyodu da serbest bırakmak, her gen için bir parametre daha eklerdi;
bu hem yanlış pozitifleri artırır hem de dokular arası faz
karşılaştırmasını anlamsız kılardı — çünkü farklı periyotlardaki fazlar
kıyaslanamaz.

---

## 1.3 · Toplam-fark açılımı

```
cos(a − b) = cos a · cos b + sin a · sin b
```

**Kelimelerle.** Bir açı farkının kosinüsünü, iki ayrı açının kosinüs ve
sinüslerinin çarpımları cinsinden yazar.

**Neden gerekli?** 1.1'deki modelde **φ parantezin içindedir**. En küçük
kareler yöntemi, yalnızca veriyle çarpılan bilinmeyenleri anında
çözebilir; trigonometrik bir fonksiyonun içine gömülmüş bir bilinmeyeni
çözemez. Onu çözmek için bir φ tahmin etmek, hatayı ölçmek, düzeltmek ve
tekrar denemek gerekirdi — yani yinelemeli bir arama. Bu arama yerel bir
çukura takılabilir ve her zaman yakınsamaz. Bu açılım, problemi tek
hamlede çözülebilir hâle getirir.

---

## 1.4 · Doğrusallaştırılmış model

```
y = M + b₁ · cos(ωt) + b₂ · sin(ωt)
```

**Kelimelerle.** Açılımı uygulayınca model bu hâle gelir. Artık `cos(ωt)`
ve `sin(ωt)` **bilinen sayılardır** — ölçüm saatlerinden, veriye hiç
bakmadan hesaplanabilirler. `M`, `b₁` ve `b₂` ise düz çarpanlardır.

**Neden önemli?** Bu, sıradan çoklu doğrusal regresyondur. Tek bir matris
işlemiyle, tam ve kesin olarak çözülür. Yineleme yok, yerel çukur yok.

**Takas.** Anlamlı iki parametreyi (A ve φ) anlamsız iki parametreyle
(b₁ ve b₂) değiş tokuş ettik. Karşılığında problem çözülebilir oldu.
1.6 ve 1.7 takası geri alır.

---

## 1.5 · En küçük kareler ölçütü

```
Σ ( gözlenen − model )²   →   en küçük
```

**Kelimelerle.** "En iyi uyum" dediğimiz şey şudur: her ölçümün modelden
sapmasını al, karesini al, hepsini topla. Bu toplamı en küçük yapan M, b₁
ve b₂ değerleri kazanır.

**Neden kare?** İki sebep. Birincisi, kare almak işareti yok eder: artı ve
eksi sapmalar birbirini götürmez. İkincisi, büyük sapmaları orantısız
cezalandırır — bir ölçüm çok uzaktaysa model onu görmezden gelemez.
Mutlak değer de işareti yok ederdi ama türevi köşeli olduğu için kapalı
çözüm vermez.

---

## 1.6 · Genlik

```
A = √( b₁² + b₂² )
```

**Kelimelerle.** `(b₁, b₂)` çiftini bir düzlemdeki **nokta** olarak düşün.
Genlik, bu noktanın orijine olan uzaklığıdır. Yani düpedüz Pisagor.

**Geometrik resim.** Bu, bölümün anlaşılması gereken yeridir. b₁ ve b₂
tek başlarına anlamsızdır; birlikte bir **vektör** oluştururlar. O
vektörün **uzunluğu** ritmin gücü, **yönü** ise tepe saatidir.

**Projeden.** `Dbp` / karaciğer: b₁ = −1,4924 · b₂ = 1,1554 → A = 1,8874.

---

## 1.7 · Akrofaz

```
φ = atan2(b₂ , b₁) × 24 / 2π   (mod 24)
```

**Kelimelerle.** Aynı noktanın **açısını** alır ve saate çevirir. `mod 24`
sonucu 0–24 aralığına sarar: 25. saat diye bir şey yoktur, o saat 1'dir.

**Neden `atan2`, `arctan(b₂/b₁)` değil?** Çünkü bölme işareti yok eder.
`(−1,5 ; +1,2)` ile `(+1,5 ; −1,2)` **aynı oranı** verir, ama düzlemde
zıt çeyreklerdedir — yani **12 saat** farklı fazlardır. `arctan` ikisini
ayırt edemez. `atan2` iki sayıyı ayrı ayrı alır, bu yüzden doğru çeyreği
bulur.

> **Dikkat — hesap tablosunda:** Excel ve Google Sheets `ATAN2(x ; y)`
> yazar, yani **önce x**. Python ise `atan2(y, x)` kullanır, yani önce y.
> Sıra ters. Karıştırırsan faz 12 saat kayar — tam da bu fonksiyonun
> engellemek için var olduğu hata.

---

## 1.8 · Tepe/dip kat farkı

```
kat = 2^(2A)
```

**Kelimelerle.** Veriler log₂ ölçeğindedir. Tepeyle dip arasında `2A`
log₂ birim vardır. Bunu kata çevirmek için 2'nin o kuvvetini alırız.

**Neden log₂?** Gen ifadesi çarpımsal davranır: "iki katına çıktı" ifadesi
"100 birim arttı" ifadesinden daha anlamlıdır. log₂ ölçeğinde her 1 birim
tam olarak 2 kat demektir.

**Projeden.** `Dbp` / karaciğer: 2^(2 × 1,8874) = **13,69 kat**.

---

## 1.9 · F testi

```
F = ( SSR / 2 ) / ( SSE / (n − 3) )
```

**Kelimelerle.** İki model yarıştırılır. **Boş model** yalnızca ortalamadır:
"bu gende ritim yok, hep aynı seviyede." **Tam model** kosinüs eğrisidir.
Kosinüs eklemek hatayı ne kadar düşürdü? Bu düşüş, eklenen iki
parametrenin bedeline değdi mi? F bunu ölçer.

**Serbestlik dereceleri.** Pay `2`: kosinüs iki parametre ekledi (b₁, b₂).
Payda `n − 3`: elimizde n ölçüm var ve üç parametre tahmin ettik.

**Neden gerekli?** Çünkü **herhangi** iki parametre eklemek hatayı biraz
düşürür. Soru düşüşün olup olmadığı değil, şansla açıklanabilecek
olandan büyük olup olmadığıdır.

**Projeden.** `Dbp` / karaciğer: hata 47,97'den 5,23'e düştü, n = 24.

---

## 1.10 · Benjamini–Hochberg (FDR)

```
p değerlerini küçükten büyüğe sırala.
i. sıradaki için:   q(i) = p(i) × m / i
Sonra sondan başa doğru en küçüğü taşı (monotonluk).
```

**Kelimelerle.** `m` toplam test sayısıdır, `i` o testin sıradaki yeridir.
Her p değeri, sırasına göre yukarı çekilir. En küçük p en sert
cezalandırılır, en büyük p neredeyse hiç.

**Neyi düzeltir?** Yüzde 5 yanlış pozitif oranıyla 226 172 test yaparsan,
hiçbir gen gerçekten ritmik olmasa bile on bir binden fazla "ritmik"
sonuç alırsın. Sadece şanstan. FDR, "anlamlı dediklerimin yüzde kaçı
yanlıştır" sorusunu kontrol altına alır.

**Neden Bonferroni değil?** Bonferroni her p'yi `m` ile çarpar — yani 226
bin ile. Bu, **ailede tek bir yanlışı bile** engellemeye çalışır. Burada
aşırı serttir: gerçek ritimleri de siler. Keşif amaçlı bir taramada
istediğimiz şey, yanlışları sıfırlamak değil, oranlarını bilinen bir
düzeyde tutmaktır.

**Projeden.** Karaciğerde ham p < 0,05 olan 7 780 gen vardı; düzeltme ve
genlik şartından sonra **3 312** gen kaldı (%16,0).

---

## 1.11 · Genlik eşiği

```
A ≥ log₂(1,2) / 2 ≈ 0,132     (yani kat ≥ 1,2)
```

**Kelimelerle.** q < 0,05 olmak yetmez; ritmin **en az 1,2 kat** olmasını
da şart koştuk.

**Neden?** İstatistiksel anlamlılık ile biyolojik önem aynı şey değildir.
Ölçüm sayısı arttıkça, çok küçük ama çok tutarlı bir salınım da anlamlı
çıkabilir. %3'lük bir ritmin hücre için bir anlamı olması beklenmez.

> **Blok 5 bu eşiği sorgular:** 1,2 keyfî bir sayıdır. Değiştirsen
> sonuçlar değişir mi? Bunu kimse test etmedi — senin işin bu.

---

# BLOK 2 — ΔCCD: tümörde saat bozulması

Burada temel bir sorun var: insan tümörleri ameliyathaneden gelir,
**hangi saatte alındıkları kayıtlı değildir**, ve her hastadan tek örnek
vardır. Kosinör için zaman serisi gerekir; burada o yoktur. Yani tümörde
ritim **ölçülemez**. Bu bölümdeki formüller, bu imkânsızlığın etrafından
dolaşmanın yoludur.

---

## 2.1 · Spearman korelasyonu

```
ρ = sıralamalar üzerinden hesaplanan Pearson korelasyonu
```

**Kelimelerle.** İki genin ifadesini doğrudan karşılaştırmak yerine,
örnekleri her gen için küçükten büyüğe sıralar ve **sıra numaralarını**
karşılaştırır.

**Neden sıra?** Çünkü ilişkinin doğrusal olması gerekmez; yalnızca aynı
yönde gitmesi yeter. Ayrıca sıralama, aşırı uç değerlere karşı
dayanıklıdır — tek bir tuhaf örnek sonucu sürüklemez. Gen ifadesi
verisinde uç değerler çok yaygındır.

---

## 2.2 · Fisher z dönüşümü

```
z = artanh(r) = ½ · ln( (1 + r) / (1 − r) )
```

**Kelimelerle.** Korelasyon katsayısını, ortalaması alınabilir bir ölçeğe
taşır.

**Neden gerekli?** Korelasyon −1 ile +1 arasında **sıkışıktır**. 0,90 ile
0,95 arasındaki fark, 0,10 ile 0,15 arasındaki farktan çok daha
büyüktür; ama çıplak sayılar bunu göstermez. Korelasyonları doğrudan
ortalamak bu yüzden yanlıştır. Fisher dönüşümü ölçeği açar, ortalama
alınır, sonra 2.3'te geri çevrilir.

---

## 2.3 · Ağırlıklı referans örüntü

```
ağırlık = n − 3
REF = tanh(  Σ (n−3) · z   /   Σ (n−3)  )
```

**Kelimelerle.** On iki fare dokusundan elde edilen saat geni ilişkileri
tek bir **referans örüntüde** birleştirilir. Her doku, örnek sayısına
göre söz hakkı alır; sonra `tanh` ile korelasyon ölçeğine geri dönülür.

**Neden `n − 3`?** Fisher z'nin varyansı `1/(n−3)`'tür. İstatistikte bir
tahminin ağırlığı, varyansının tersidir: daha kesin ölçümün sözü daha
çok geçer. 3 sayısı, tahmin edilen parametre sayısından gelir.

**Neden fareden?** İnsanda, ölüm saati kayıtlı, çok dokulu bir referans
veri yoktur. Bu bir **sınırlılıktır** ve raporda açıkça yazılıdır.

---

## 2.4 · Alt üçgen vektör

```
12 × 12 matris  →  alt üçgen  →  66 sayı
```

**Kelimelerle.** On iki saat geninin ikili ilişkileri 144 hücrelik bir
tablo oluşturur. Ama bu tablonun köşegeni hep 1'dir (her gen kendisiyle
tam ilişkilidir) ve üst yarısı alt yarısının aynadaki görüntüsüdür.
Geriye **66 bağımsız sayı** kalır.

**Neden?** Tekrar eden bilgiyi iki kez saymamak için. 144 sayıyla
hesaplasaydık, her ilişki uzaklığa iki kez katkı verirdi ve köşegenin
sabit 1'leri uzaklığı suni olarak küçültürdü.

---

## 2.5 · Saat korelasyon uzaklığı (CCD)

```
CCD = √( Σ ( v − v_referans )² )
```

**Kelimelerle.** 66 sayıdan oluşan iki listeyi — biri bu dokudan, biri
referanstan — alır ve aralarındaki **Öklid uzaklığını** ölçer. Yani 66
boyutlu uzayda iki nokta arasındaki düz çizgi mesafesi.

**Jürinin soracağı soru: neden Öklid?** Çünkü uzaklığın her ilişkiye eşit
ve simetrik davranmasını istiyoruz. Öklid uzaklığı, büyük sapmaları
(kare aldığı için) daha ağır cezalandırır — bu da istediğimiz şeydir:
bir ilişkinin tamamen tersine dönmesi, hafifçe zayıflamasından çok daha
anlamlıdır. Shilts ve arkadaşları (2018) bu ölçüyü bu şekilde tanımladı;
biz onların yöntemini kullandık ve sonuçlarını bağımsız olarak
yeniden ürettik.

> **Eksik değer düzeltmesi.** Bazı kohortlarda bazı saat genleri
> ölçülmemiştir. Bu durumda uzaklık, kullanılabilen ilişki sayısına
> bölünüp 66 ile çarpılarak **ölçek korunur**. Yoksa eksik veri olan
> kohortlar yapay olarak "daha az bozuk" görünürdü.

---

## 2.6 · ΔCCD

```
ΔCCD = CCD(tümör) − CCD(normal)
```

**Kelimelerle.** Tümör dokusu referans örüntüden ne kadar uzak? Aynı
hastaların normal dokusu ne kadar uzak? Farkı al.

**Neden fark?** Çünkü her dokunun kendi taban değeri vardır. Prostatın
sağlıklı dokusu bile referanstan uzaktır. Çıplak CCD'yi kullansaydık,
dokular arası farkı tümör bozulmasıyla karıştırırdık. Fark almak, her
kohortu **kendi normaline** göre değerlendirir.

**Projeden.** 11 kanserin tamamında ΔCCD > 0. En büyüğü LUSC (+1,79),
en küçüğü PRAD (+0,009).

---

## 2.7 · Permütasyon testi ve +1 düzeltmesi

```
Etiketleri (tümör / normal) rastgele karıştır, sahte ΔCCD hesapla.
Bunu m = 1000 kez tekrarla.

p = ( b + 1 ) / ( m + 1 )        b = gerçeği geçen sahte sayısı
```

**Kelimelerle.** Elimizde ΔCCD'nin kuramsal dağılımı yok — formülü
yazılmış bir test yok. O hâlde dağılımı **veriden üretiriz**: etiketlerin
hiçbir anlamı olmasaydı ΔCCD nasıl dağılırdı? Gerçek değerimiz bu
dağılımın neresinde?

**Neyi karıştırıyoruz?** Hangi örneğin tümör, hangisinin normal olduğunu.
Örneklerin kendisini veya gen ifadelerini değil. Böylece "tümör olmak"
etiketinin bir anlamı olup olmadığını sınarız.

**+1'ler neden var?** (Phipson & Smyth, 2010) Eğer 1000 permütasyonun
hiçbiri gerçeği geçmezse, ham hesap p = 0/1000 = 0 verir. Ama **p = 0
imkânsızdır** — yalnızca 1000 denemede görmedin demektir. +1 düzeltmesi
p'yi en düşük 1/1001 ≈ 0,001'de tutar; yani sonsuz kesinlik iddia
etmeyi engeller.

**Projeden.** LUSC'de 1000 sahtenin hiçbiri gerçeği geçmedi. PRAD'da
büyük kısmı geçti.

---

# BLOK 3 — Sağlamlık kontrolleri

Beş kontrol. İkisi projenin kendi bulgularını çürüttü. Jürinin en çok
soracağı bölüm burasıdır.

---

## 3.1 · Negatif kontrol z skoru

```
z = ( gerçek genlik − sahte kümelerin ortalaması ) / sahte kümelerin SD'si
```

**Kelimelerle.** Gerçek ilaç geni kümesinin ürettiği V(t) eğrisinin
genliği, aynı dokudan rastgele seçilmiş kümelerin ürettiklerinden kaç
standart sapma uzakta?

**Eşleştirme neden şart?** Rastgele kümeler gelişigüzel seçilmez: **aynı
dokuda**, **aynı sayıda gen**, **aynı rol dağılımıyla** seçilir. Üç gen
yerine otuz gen alsaydık, ortalama alma gürültüyü daha çok söndürür ve
genlik yapay olarak düşerdi — karşılaştırma haksız olurdu.

**Projeden — ve bu projenin en önemli sonucu.** 29 ilaç–doku çiftinden
**hiçbiri** rastgeleden anlamlı olarak ayrılmadı. Medyan z = −0,21.
5-FU/karaciğer çifti z = +2,77 ile en iyi dördüncüdür, ama 29 test
düzeltildiğinde q = 0,15 — anlamsız.

> **Jüriye söylemen gereken ayrım:** "Öngörülerimiz **yanlış**"
> demiyoruz. "Öngörülerimiz **rastgeleden ayırt edilemiyor**" diyoruz.
> Bu ikisi aynı şey değildir. 5-FU tahmini yine bir saat isabetli
> olabilir; ama bunu ilacın farmakolojisine bağlayamayız.

---

## 3.2 · Eşleştirilmiş t testi

```
Her kohort için farkı al (tümör − normal), farkların ortalaması
sıfırdan büyük mü diye test et.
```

**Kelimelerle.** On bir kohortun her birinde bir ΔCCD var. Bu on bir
sayının ortalaması, sıfırdan anlamlı ölçüde büyük mü?

**Neden eşleştirilmiş?** Çünkü her kohortun tümörü ve normali **aynı
dokudan** gelir. Bağımsız bir test, kohortlar arası doğal farkları
gürültü sayardı. Eşleştirme, her kohortu kendi içinde karşılaştırır.

**Projeden.** p = 6,9 × 10⁻⁵.

---

## 3.3 · Alt-örnekleme kontrolü

```
Tümör sayısını normal sayısına indir, ΔCCD'yi yeniden hesapla.
```

**Kelimelerle.** Bazı kohortlarda 502 tümöre karşı 51 normal vardı.
Korelasyon tahmini küçük örneklemde daha gürültülüdür — bu, sonucu
uyduruyor olabilir mi?

**Yanlılığın yönü.** Gürültülü korelasyonlar normalin CCD'sini
**yükseltir**, yani ΔCCD'yi **küçültür**. Demek ki yanlılık bizim
aleyhimize çalışıyordu.

**Projeden.** Eşitlendiğinde 11/11 hâlâ pozitif, ve ΔCCD ortalama
**+0,113 büyüdü**. Kontrol H3'ü zayıflatmadı, güçlendirdi.

---

## 3.4 · Tavan etkisi: "pay"

```
pay = rastgele CCD medyanı − CCD(normal)
```

**Kelimelerle.** Bir dokunun saati, tamamen rastgeleye dönmeden önce ne
kadar bozulabilir? Normal dokunun düzeni ne kadar iyiyse, bozulacak yer
o kadar çoktur.

**Ne açıklıyor?** PRAD'ın normal dokusu zaten rastgeleye en yakın
olandır — payı 11 kohort içinde en küçüktür. Yani prostatın istisna
olması, tümörde saatinin korunmasından değil, **korunacak bir düzeni
olmamasından** kaynaklanıyor olabilir.

**Projeden.** Pay ile ΔCCD arasında r = +0,57, **p = 0,068**.

> **Dikkat:** p > 0,05. Bu bir **hipotezdir**, gösterilmiş bir açıklama
> değil. Jüriye böyle anlatmalısın.

---

## 3.5 · Güç analizi

```
gereken n = ( (z_α + z_β) / artanh|r| )² + 3

mevcut güç = Φ( artanh|r| · √(n − 3) − z_α )
```

**Kelimelerle.** "Anlamlı çıkmadı" demek, "ilişki yok" demek değildir.
Belki ilişki vardır ama elimizdeki veri onu görmeye yetmemiştir. Güç
analizi bunu sayıya döker: bu büyüklükteki bir ilişkiyi yakalamak için
kaç kohort gerekirdi, ve 11 kohortla yakalama şansımız neydi?

**Neden önemli?** Çünkü negatif bir sonucu dürüstçe raporlamanın yolu
budur. "Bulamadık" ile "yoktur" arasındaki farkı ancak güç gösterir.

**Projeden.** 11 kohortla tavan etkisi testinin gücü yalnızca **%45**.
Yani ilişki gerçekten var olsa bile, bu büyüklükte bir çalışmada onu
kaçırma ihtimalimiz yarıdan fazlaydı.

---

## 3.6 · Pearson korelasyonu

```
r = iki değişkenin birlikte değişiminin, ayrı ayrı yayılımlarına oranı
```

**Kelimelerle.** İki sayı dizisi birlikte mi hareket ediyor? +1 tam
birlikte, 0 ilişkisiz, −1 tam ters.

**Nerede kullanıldı?** Tavan etkisi testinde (pay ↔ ΔCCD) ve hücre
karışımı kontrolünde (bağışıklık/stroma vekil skoru ↔ ΔCCD).

**Spearman'dan farkı.** Pearson **doğrusal** ilişkiyi, Spearman
**sıralama** ilişkisini ölçer. Her ikisini de hesapladık; ikisi de aynı
yönü gösterdiğinde sonuca daha çok güvenilir.

---

# BLOK 4 — Sayıları kendin doğrula

Bu blokta yeni formül yok; var olanların **kaynağını** görüyorsun. Ama
zenginleşme tablosunu okuyabilmek için iki şey gerekir.

---

## 4.1 · Fisher kesin testi

```
            ritmik    ritmik değil
panel         a             b
genom geneli  c             d
```

**Kelimelerle.** Dört sayılık bir tablo kurar ve şunu sorar: panel
genlerinin ritmik olma oranı, genom genelinden anlamlı ölçüde yüksek
mi? "Kesin" denmesinin sebebi, yaklaşık bir dağılım kullanmak yerine
olasılığı **doğrudan sayarak** hesaplamasıdır.

**Neden ki-kare değil?** Ki-kare bir yaklaşımdır ve hücre sayıları
küçüldüğünde güvenilirliğini yitirir. Bazı dokularda paneldeki ritmik
gen sayısı tek hanelidir; orada kesin test gerekir.

---

## 4.2 · Odds oranı

```
odds oranı = (a / b) / (c / d)
```

**Kelimelerle.** Panel genlerinin ritmik olma bahis oranı, genom
genelininkinin kaç katı? 1 ise fark yok; 2 ise iki katı.

**Yüzdeyle farkı.** Yüzdeler "ne kadar", odds oranı "kaç kat" sorusunu
cevaplar. Rapordaki "1,8–3,1 kat zenginleşme" ifadesi bu sayıdan gelir.

**Projeden.** Karaciğer: arka plan %15,9 → panel %25,9 → odds oranı
**1,84** (q = 0,031). On iki dokunun **beşinde** zenginleşme anlamlıdır;
odds oranları 1,8 ile 3,1 arasındadır.

> **İki yüzdeyi karıştırma.** 1.10'da karaciğerde ritmik gen oranı
> **%16,0** olarak geçti; burada **%15,9** yazıyor. İkisi de doğrudur,
> ama farklı şeyleri sayarlar. %16,0 karaciğerdeki **bütün** genlerin
> oranıdır (3 312 / 20 742). %15,9 ise arka plandır: panel genleri
> **çıkarıldıktan sonra** kalan genlerin oranı (3 292 / 20 666).
>
> Fisher testi için doğru olan ikincisidir. Panel genlerini hem panelde
> hem arka planda saymak, grubu kendisiyle karşılaştırmak olurdu — bu da
> zenginleşmeyi olduğundan küçük gösterirdi.

---

# BLOK 5 — V(t) ve kendi analizin

---

## 5.1 · Duyarlılık skoru V(t)

```
V(t) = ortalama over genler [  w · A · cos( 2π (t − φ) / 24 )  ]
```

**Kelimelerle.** Her ilaç geni için 1.1'deki kosinüs eğrisini al, rolüne
göre artı veya eksi işaretle, hepsinin ortalamasını al. Çıkan eğri,
dokunun gün boyunca ilaca ne kadar duyarlı olduğunun tahminidir.

**Ağırlıklandırma.** Her gen **kendi genliğiyle** çarpılır. Böylece ritmi
güçlü genler skoru çok, düz genler az etkiler. Bu yüzden V(t) için ayrıca
genlik eşiği uygulanmadı — zayıf genler zaten kendiliğinden az katkı
verir.

---

## 5.2 · Rol ağırlıkları

```
w = +1   hedef · aktivasyon · alım · kofaktör
w = −1   inaktivasyon · atılım · detoks · DNA onarımı
```

**Kelimelerle.** Bir gen ilacın hedefiyse ya da ilacı hücreye alıp
etkinleştiriyorsa, o gen yüksekken doku **daha duyarlıdır** → artı. Bir
gen ilacı parçalıyor, atıyor ya da ilacın açtığı DNA hasarını onarıyorsa,
o gen yüksekken doku **daha korunaklıdır** → eksi.

**Bu modelin zayıf noktası.** Ağırlıklar ±1'dir; yani her genin eşit
ağırlıkta olduğu varsayılır. Gerçekte bir hedef genin katkısı bir detoks
geninkinden çok farklı olabilir. Bu bir **sınırlılıktır** ve 3.1'deki
negatif kontrolün bu modeli neden çürüttüğünün olası sebeplerinden
biridir.

---

## 5.3 · En güvenli saat ve kaldıraç

```
en güvenli saat = V(t)'nin en küçük olduğu t
kaldıraç        = max V − min V
kat             = 2^kaldıraç
```

**Kelimelerle.** Eğrinin dibi en güvenli saat, tepesi en riskli saattir.
İkisi arasındaki fark, zamanlamanın **ne kadar işe yarayabileceğini**
gösterir: fark küçükse saati değiştirmenin pratik bir anlamı yoktur.

**Projeden.** 5-FU / karaciğer: en güvenli CT 8 · kaldıraç 0,51 log₂ ·
1,42 kat.

---

## 5.4 · Güvenli pencere

```
V(t) ≤ V_min + 0,10
```

**Kelimelerle.** Yalnızca tek bir saati söylemek pratikte işe yaramaz;
klinikte bir aralık gerekir. En iyi değerin 0,10 log₂ birim üstünde
kalan bütün saatler "yeterince iyi" sayılır.

**Neden mutlak eşik, oransal değil?** Oransal bir eşik (örneğin "en iyi
değerin %10 fazlası") saf bir kosinüs eğrisinde **her zaman yaklaşık 8
saat** verir ve ilaçları birbirinden ayırt edemez. Mutlak eşikte ise
ritmi güçlü ilaçlarda pencere daralır — ki olması gereken budur.

---

## 5.5 · Tür çevirisi

```
insan saati = ( CT − 5 )  mod 24
```

**Kelimelerle.** Fare gecenin başında aktiftir; insan gündüz. Fare
sirkadiyen zamanını insan saatine çevirmek için sabit bir kayma
uygulanır.

**Bu güvenilir mi?** Blok 3'te sınandı: ölüm saati kayıtlı 292 insan
korteks örneğiyle karşılaştırıldığında ortalama hata **0,88 saat** çıktı.
Yani tür çevirisi, H2'nin başarısızlığının sebebi **değildir**.

---

## 5.6 · Dairesel fark

```
fark = ( a − b + 12 )  mod 24  −  12      → −12 ile +12 arası
```

**Kelimelerle.** İki saat arasındaki en kısa mesafeyi verir. Saat 23 ile
saat 1 arasındaki fark 22 saat değil, **2 saattir**.

**Neden gerekli?** Faz dairesel bir büyüklüktür. Düz çıkarma kullanmak,
gece yarısını geçen bütün karşılaştırmaları bozardı.

---

## 5.7 · Senin yazacağın analiz

Blok 5'te yeni bir formül **yazmayacaksın**; var olan birini
sorgulayacaksın: 1.11'deki **1,2 kat eşiği**.

Soru şu: eşiği 1,0 · 1,1 · 1,2 · 1,3 · 1,5 · 2,0 yaparsan, 4.1'deki
Fisher testi hâlâ anlamlı çıkar mı? Yani H1 bu keyfî seçime bağımlı mı?

Bunu kimse test etmedi. Sonucu ne çıkarsa çıksın, **senin bulgun**
olacak — ve beyandaki en güçlü cümle oradan gelecek.

---

# BLOK 6 — Formüller nereden geldi

Hangi formülün kimden alındığını bilmek, jüri karşısında "bu yöntemi
nereden buldunuz" sorusunun cevabıdır.

| Formül | Kaynak |
|---|---|
| Kosinör regresyonu (1.1–1.9) | Klasik yöntem; Halberg ve ark. 1967'ye dayanır |
| Benjamini–Hochberg (1.10) | Benjamini & Hochberg, 1995 |
| CCD ve ΔCCD (2.3–2.6) | **Shilts, Chen & Hughey, 2018**, *PeerJ* 6:e4327 |
| Permütasyon +1 düzeltmesi (2.7) | Phipson & Smyth, 2010 |
| Fare atlası verisi | Zhang ve ark., 2014, *PNAS* 111:16219 |
| İnsan korteks faz verisi (5.5) | Chen ve ark., 2016, *PNAS* 113:206 |
| JTK benzeri çapraz doğrulama | Hughes ve ark., 2010, *J Biol Rhythms* 25:372 |
| 5-FU klinik çapası | Lévi ve ark., 1994, *JNCI* 86:1608 |

**V(t) skoru (5.1–5.4) bu projeye özgüdür.** Literatürden alınmadı; bu
çalışma için kuruldu. Ve 3.1'deki negatif kontrol, onu çürüttü. Bir
yöntemi kendin kurup kendi kontrolünle çürütmek, kötü bir sonuç değil —
bilimsel olarak **doğru** olan şeydir.

---

# BLOK 7 — Beyan

Bu blokta formül yoktur. Ama burada yazacağın cümleler, yukarıdaki
formüllerin **kaçını gerçekten anladığına** bağlıdır.

Kendine şu testi uygula. Aşağıdakileri **bu belgeye bakmadan**
anlatabiliyor musun?

| | Soru |
|---|---|
| 1 | Periyot neden 24'e sabitlendi? |
| 2 | `cos(a−b)` açılımı hangi sorunu çözüyor? |
| 3 | `atan2` neden gerekli? Somut bir sayı çiftiyle anlat. |
| 4 | F testinde yarışan iki model hangisi? |
| 5 | Neden Benjamini–Hochberg, Bonferroni değil? |
| 6 | ΔCCD neden Öklid uzaklığı? |
| 7 | Permütasyon testi tam olarak neyi karıştırıyor? |
| 8 | `(b+1)/(m+1)` düzeltmesi neden var? |
| 9 | Negatif kontrolde rastgele kümeler neye göre eşleştirildi? |
| 10 | "Yanlış" ile "rastgeleden ayırt edilemiyor" farkı nedir? |

Hepsini anlatabiliyorsan, beyana şunu yazabilirsin: **yöntemi anladım.**
Anlatamadığın varsa, beyanda onu da yaz. Eksiğini yazmak beyanı
zayıflatmaz — jüri iddiayı değil, dürüstlüğü ölçer.
