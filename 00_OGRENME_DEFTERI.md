# Öğrenme Defteri — projeyi öğren, beyanı yaz

**Amaç:** Bu defteri bitirdiğinde iki şeyin olacak. Birincisi, projeyi jüri
karşısında savunabilecek kadar anlamış olacaksın. İkincisi, raporun
**"İnsan müdahalesi"** alanına yazacağın cümleler elinde hazır olacak —
çünkü her blok sonunda yazdığın notlar o beyanı oluşturuyor.

**Süre:** 7 blok, toplam yaklaşık 11 saat. Bir günde bitmesi gerekmiyor.
**Son başvuru:** 4 Ocak 2027, 17:30.

---

## NASIL KULLANILIR

Her blok üç parçadan oluşur:

| Parça | Ne yapacaksın |
|---|---|
| **ÇALIŞTIR** | Komutu aynen yaz, çıktıyı baştan sona oku |
| **CEVAPLA** | Soruları **kâğıda elle** yaz. Bakmadan. |
| **DEFTERE YAZ** | Beyana girecek cümleyi yaz. Tarih at. |

**Komutları kopyalarken:** yalnızca gri kutudaki satırı al. Açıklama
satırlarını, tablo satırlarını, tırnak işaretlerini alma. Her komut **tek
satırdır** — ekranda iki satıra sarsa bile.

---

## TEK KURAL

**Bu defterdeki hiçbir soruyu Claude cevaplamayacak.**

Cevabı ona yazdırırsan beyanın yalan olur. Rehberin 2.3. bölümü bunu
bilimsel araştırma etiği ihlali sayıyor; yaptırımı öğrenci ve danışman için
3 yıl men.

Takıldığında sorabileceklerin: "bu satır ne yapıyor", "neden böyle",
"cevabım doğru mu". Soramayacakların: "cevabı yaz", "benim yerime çalıştır".

---

## BLOK 1 — Kosinör regresyonu · 90 dk

Projenin temeli. Raporundaki her akrofaz, her genlik, 3B buluttaki
27 098 noktanın her biri bu hesaptan çıkıyor.

### ÇALIŞTIR

```
~/tubitak-kronoterapi/calistir.sh kosinor Dbp Liver
```

Çıktıyı ADIM 0'dan ADIM 6'ya kadar oku. Acele etme; betik her adımı
bilerek ayrı ayrı yazdırıyor.

Sonra kodu aç ve çıktıyla **eşleştirerek** oku:

```
open -e ~/tubitak-kronoterapi/code/ogren_01_kosinor.py
```

### CEVAPLA — kâğıda, bakmadan

1. Periyot neden 24 saate **sabitlendi**? Veriden tahmin etseydik ne
   olurdu?
2. `cos(a−b)` açılımı tam olarak hangi sorunu çözüyor? Açılım olmasaydı
   φ'yi nasıl bulmak zorunda kalırdık?
3. `(b₁, b₂)` çiftinin geometrik anlamı nedir? A ve φ bu resimde nerede?
4. Neden `atan2`, `arctan(b₂/b₁)` değil? Somut bir sayı çiftiyle anlat.
5. F testinde yarışan iki model hangisi? "Boş model" ne demek?
6. Benjamini–Hochberg neyi düzeltiyor? Neden Bonferroni değil?

### ÇALIŞTIR — dört karşılaştırma

Her biri raporundaki ayrı bir iddiayı sınıyor. Her biri için **bir cümle**
yaz.

```
~/tubitak-kronoterapi/calistir.sh kosinor Arntl Liver
```
```
~/tubitak-kronoterapi/calistir.sh kosinor Dpyd Liver
```
```
~/tubitak-kronoterapi/calistir.sh kosinor Dpyd BrownFat
```
```
~/tubitak-kronoterapi/calistir.sh kosinor Arntl Muscle
```

Sırayla cevapla: Dbp ile Arntl arasındaki faz farkı kaç saat ve **neden**?
Dpyd karaciğerde ritmik mi — bu neden şaşırtıcı? Aynı gen kahverengi yağda
neden farklı? Kasta saat çalışıyor mu?

### DEFTERE YAZ

> Blok 1'i bitirdiğim tarih: ................
>
> Kendim çalıştırdığım komutlar: ................................
>
> Anladığım ve kendi cümlelerimle anlatabildiğim kısım:
> ................................................................
>
> Hâlâ tam anlamadığım kısım: ....................................

Son satırı boş bırakma. Beyanın gücü, bilmediğini de yazmandan gelir.

---

## BLOK 2 — ΔCCD · 90 dk

Tümörde saat bozulması. H3'ün tamamı buna dayanıyor.

### ÇALIŞTIR

```
~/tubitak-kronoterapi/calistir.sh ccd LIHC
```
```
~/tubitak-kronoterapi/calistir.sh ccd LUSC
```
```
~/tubitak-kronoterapi/calistir.sh ccd PRAD
```

### CEVAPLA

1. TCGA tümörlerinde **neden kosinör yapılamıyor**? Eksik olan tam olarak
   ne?
2. 12 saat geni → 144 hücre → 66 sayı. Bu indirgeme neden yapılıyor?
3. Referans örüntü neden **fareden** alınıyor? Bunun sakıncası ne?
4. Öklid uzaklığı burada neyi ölçüyor? Başka bir uzaklık ölçüsü kullansak
   sonuç değişir miydi?
5. Permütasyon testi tam olarak neyi karıştırıyor? Neden bu karıştırma
   doğru "şans" tanımını veriyor?
6. `p = (b+1)/(m+1)` — **+1'ler neden var**? (Phipson & Smyth, 2010)
7. LUSC'de 200 sahtenin hiçbiri gerçeği geçmedi. PRAD'da 72'si geçti. Bu
   fark ne anlatıyor?

### DEFTERE YAZ

> Blok 2'yi bitirdiğim tarih: ................
>
> Üç kohortu karşılaştırınca kendi gördüğüm şey:
> ................................................................
>
> Anlamadığım kısım: ............................................

---

## BLOK 3 — Sağlamlık kontrolleri · 90 dk

**Projenin en güçlü ve en tehlikeli kısmı.** Beş kontrolden ikisi kendi
bulgularını çürüttü. Jüri bunu soracak.

### ÇALIŞTIR — beşi de düz metin, kod okumana gerek yok

```
open -e ~/tubitak-kronoterapi/results/10_rapor.txt
```
```
open -e ~/tubitak-kronoterapi/results/11_rapor.txt
```
```
open -e ~/tubitak-kronoterapi/results/12_rapor.txt
```
```
open -e ~/tubitak-kronoterapi/results/13_rapor.txt
```
```
open -e ~/tubitak-kronoterapi/results/14_rapor.txt
```

### CEVAPLA

1. **En kritik soru:** Negatif kontrol tam olarak neyi çürüttü?
   *"Öngörülerimiz yanlış"* ile *"öngörülerimiz rastgeleden ayırt
   edilemiyor"* aynı şey mi? Farkı bir cümleyle anlat.
2. Negatif kontrolde rastgele gen kümeleri neye göre **eşleştirildi**?
   Eşleştirmeseydik karşılaştırma neden haksız olurdu?
3. Alt-örnekleme H3'ü neden **güçlendirdi**? Yanlılığın yönü ne tarafa
   çalışıyordu?
4. Tür çevirisi sınandı ve 0,88 saat hata çıktı. Bu, H2'nin başarısızlığını
   açıklıyor mu? Neden?
5. Tavan etkisi testi r = +0,57 verdi ama p = 0,068. Bu sonucu jüriye nasıl
   anlatırsın?
6. JTK benzeri ikinci yöntem neyi doğruladı, neyi doğrulamadı?

### DEFTERE YAZ

> Blok 3'ü bitirdiğim tarih: ................
>
> Negatif kontrolün ne yaptığını kendi cümlelerimle:
> ................................................................
>
> Bu beni projenin sonucu hakkında şuna ikna etti:
> ................................................................

---

## BLOK 4 — Sayıları bağımsız doğrula · 60 dk

Rapordaki sayıların **kaynağını kendin görmen** gerekiyor.

### ÇALIŞTIR — tabloları aç

```
open -e ~/tubitak-kronoterapi/results/A_zenginlesme.tsv
```
```
open -e ~/tubitak-kronoterapi/results/D_ccd.tsv
```
```
open -e ~/tubitak-kronoterapi/results/I_negatif_kontrol.tsv
```

### YAP

Raporu aç, **en az 10 sayı** seç ve her birini tablodan bul. Bir liste
yap: *rapordaki sayı → hangi dosyanın hangi satırı → tuttu / tutmadı.*

Şunları mutlaka kontrol et:

- 11 kohortun tamamında ΔCCD > 0 mı?
- Kaç kohortta q < 0,05?
- PRAD'ın ΔCCD'si gerçekten en küçük mü?
- Zenginleşme kaç dokuda anlamlı?
- Negatif kontrolde kaç çift anlamlı çıktı?

Bir sayı **tutmazsa** bana söyle. Tutmaması beklenmiyor ama kontrolün
anlamı tam olarak bu.

### DEFTERE YAZ

> Blok 4'ü bitirdiğim tarih: ................
>
> Bağımsız doğruladığım sayı adedi: ......
>
> Kullandığım tablolar: .........................................
>
> Tutmayan sayı: ................................................

---

## BLOK 5 — Kendi analizini yaz · 120 dk ⭐

**Beyandaki en güçlü cümle buradan çıkacak.** Diğer bloklar "anladım" der;
bu blok "yaptım" der.

### SORU

Ritmik sayılma eşiği **1,2 kat** seçildi. Bu eşik keyfî. Değiştirsen H1
hâlâ anlamlı çıkar mı?

### YAP

`code/ogren_01_kosinor.py` dosyasını örnek alarak kendi betiğini yaz:
`code/ogren_03_esik.py`

Yapması gerekenler:

1. `results/cosinor_all.tsv.gz` dosyasını oku
2. Eşiği 1,0 · 1,1 · **1,2** · 1,3 · 1,5 · 2,0 olarak sırayla uygula
3. Her eşikte karaciğer için panel oranı ve genom oranını hesapla
4. Oranı ve Fisher testi p değerini yazdır
5. Sonucu bir cümleyle yorumla

**Kuralım:** kodu ben yazmayacağım. Takıldığın satırı göster, hatayı
birlikte okuruz, ne yapman gerektiğini anlatırım — ama satırları sen
yazacaksın. Yoksa blok anlamını kaybeder.

### DEFTERE YAZ

> Blok 5'i bitirdiğim tarih: ................
>
> Yazdığım betik: code/ogren_03_esik.py
>
> Bulduğum sonuç: ...............................................
>
> Takıldığım ve yardım aldığım yer: .............................

Son satırı dürüst doldur. "Hiç yardım almadım" yazma, doğru değilse.

---

## BLOK 6 — Kaynakları kendin oku · 150 dk

Raporda 13 kaynak var. En az **üçünü** kendin oku.

### ÖNCELİK SIRASI

| Kaynak | Neden önemli | Nerede geçiyor |
|---|---|---|
| **Shilts, Chen & Hughey 2018**, *PeerJ* 6:e4327 | ΔCCD yöntemi buradan; prostat istisnasını da onlar bulmuş | H3'ün tamamı |
| **Zhang ve ark. 2014**, *PNAS* 111:16219 | Fare atlası; bütün ritim verisi | Veri kaynağı |
| **Lévi ve ark. 1994/1997** | 5-FU kronoterapi çapası | H2 |
| Hughes ve ark. 2010 | JTK_CYCLE | Blok 3, çapraz doğrulama |
| Chen ve ark. 2016, *PNAS* 113:206 | İnsan korteksi, ölüm saati kayıtlı | Tür çevirisi |

Hepsi PubMed'de açık erişim. Her biri için **üç cümle** yaz: ne yapmışlar,
ne bulmuşlar, senin projenle ilişkisi ne.

### DEFTERE YAZ

> Blok 6'yı bitirdiğim tarih: ................
>
> Okuduğum makaleler: ...........................................
>
> Her biri için yazdığım üç cümle: (ayrı kâğıtta)
>
> Okurken fark ettiğim, raporda eksik/yanlış olan şey:
> ................................................................

---

## BLOK 7 — Beyanı yaz · 45 dk

Altı bloğun "DEFTERE YAZ" notlarını önüne koy. Beyan bunlardan çıkacak.

### BEYANIN YAPISI

Raporda dört alan var. İlk üçü dolu ve doğru. **Dördüncüsü senin.**

```
**İnsan müdahalesi:** ....................................
```

Şu dört şeyi, **yalnızca gerçekten yaptıysan**, yaz:

| # | Ne yazılacak | Hangi bloktan |
|---|---|---|
| 1 | Kodun hangi kısımlarını kendin çalıştırdın ve anladın | Blok 1, 2, 3 |
| 2 | Hangi sayıları bağımsız doğruladın | Blok 4 |
| 3 | Hangi kaynakları kendin okudun | Blok 6 |
| 4 | Metnin hangi bölümlerini kendi cümlelerinle yazdın | Rapor yazımı |

Blok 5'i yaptıysan beşinci bir cümle daha hakkın var: **kendi yazdığın
analiz**. Beyanın en güçlü cümlesi odur.

### DOĞRU YAZMANIN ÜÇ KURALI

**1. Sayı ver, sıfat verme.**
Zayıf: *"Kodu detaylıca inceledim."*
Güçlü: *"[N] betiği satır satır okudum ve [N] karşılaştırmayı kendim
çalıştırdım."*

**2. Yapmadığını yazma.**
Jüri sunumda sana yöntem soracak. Beyanda yazan ama cevaplayamadığın her
şey aleyhine çalışır.

**3. Eksiğini de yaz.**
*"Kodun tamamını yazacak düzeyde Python bilmiyorum; analiz hattı yapay zekâ
aracıyla üretildi"* cümlesi beyanı **zayıflatmaz, güçlendirir.** Jüri
dürüstlüğü ölçer, iddiayı değil.

### YANLIŞ ÖRNEKLER — bunları yazma

| Yazma | Neden |
|---|---|
| "Yapay zekâ yalnızca dil düzeltmesi için kullanıldı" | Doğru değil |
| "Kodu birlikte geliştirdik" | Tek satır yazmadıysan değil |
| "Yapay zekâdan destek alınmıştır" | Belirsiz; alan *ne kadar* ve *nasıl* soruyor |
| "Tüm analizleri kendim yaptım" | Doğru değil |

### SON ADIM

Beyanı yazdıktan sonra `docs/PROJE_RAPORU.md` dosyasında şu satırı bul ve
kendi metninle değiştir:

```
**İnsan müdahalesi:** *(Öğrenci tarafından doldurulacaktır.)* ...
```

Üstündeki **⚠ ÖĞRENCİNİN DİKKATİNE** kutusunu da sil — o kutu sana
hatırlatma içindi, jüriye gitmemeli.

Sonra `.docx`'i yenile:

```
~/tubitak-kronoterapi/calistir.sh 15
```

---

## İLERLEME

- [ ] **Blok 0** · Hazırlık · 15 dk
- [ ] **Blok 1** · Kosinör · 90 dk
- [ ] **Blok 2** · ΔCCD · 90 dk
- [ ] **Blok 3** · Sağlamlık kontrolleri · 90 dk
- [ ] **Blok 4** · Sayı doğrulama · 60 dk
- [ ] **Blok 5** · Kendi analizin · 120 dk ⭐
- [ ] **Blok 6** · Kaynak okuma · 150 dk
- [ ] **Blok 7** · Beyanı yaz · 45 dk

---

## JÜRİ SORULARI — blokları bitirdikçe cevaplanabilir hâle gelir

### Yöntem

1. Kosinör nedir, neden sinüs varsayımı yapıyoruz?
2. Periyot neden 24'e sabit?
3. `atan2` neden gerekli?
4. FDR nedir, neden Bonferroni değil?
5. ΔCCD neden Öklid uzaklığı?
6. Permütasyon testi neyi karıştırıyor?
7. `(b+1)/(m+1)` düzeltmesi neden?

### Sonuçlar

8. H2'yi ne çürüttü?
9. "Rastgeleden ayırt edilemiyor" ile "yanlış" farkı ne?
10. H3 alt-örneklemeyle neden güçlendi?
11. PRAD neden istisna? (Dikkat: tavan etkisi bir **hipotez**, p = 0,068)
12. İskelet kası iç kontrolü ne gösterdi?
13. DPYD neden ritmik değil — bu 5-FU sonucunu çürütür mü?

### Proje hakkında

14. Bu fikir nereden çıktı?
15. Yapay zekâyı ne kadar kullandın?
16. Sonuçların klinik karşılığı ne? (Dikkat: **tıbbi tavsiye değil**)
