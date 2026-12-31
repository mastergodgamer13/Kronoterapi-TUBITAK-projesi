# TÜBİTAK 2204-A — Senin Yapman Gerekenler

**Bugün:** 13 Aralık 2026, Pazar · **Son başvuru:** 4 Ocak 2027, 17:30 (TYBS)
**Kalan: 22 gün**

Bu plan yalnızca **senin elinle yapman gereken** işleri listeler. Yapılmış
olanlar aşağıda ayrıca yazılı; onları tekrar yapma.

---

## ZATEN YAPILMIŞ — tekrar etme

| | Durum |
|---|---|
| Veri indirme, analiz hattı (15 adım, 18 betik) | Çalışır, doğrulanmış |
| Rapor taslağı `.docx` | 20/20 sayfa, TÜBİTAK biçimli |
| 7 şekil (PNG 300 dpi + PDF) | Hazır |
| Poster **metni** | Hazır — tasarım değil |
| Etkileşimli web aracı | Çalışır, `7_ETKILESIMLI_ARAC/` |
| Ek belgeler (24 dosya, 2 klasör) | Hazır |

**Not:** Bu işlerin tamamı yapay zekâ aracıyla üretildi. Rehberin 2.3.
bölümü projenin öğrenci tarafından yapılmasını şart koşuyor. Aşağıdaki
işler o açığı kapatmak içindir — süs değil, projenin geçerliliği buna
bağlı.

---

## ÖNCE BUNLAR — bugün hallet, 1 saat

Bunlar olmadan diğer her şey boşa gider.

- [ ] **Danışman öğretmenin var mı?** 2204-A danışmansız başvuru kabul
      etmiyor. Yoksa bu, listedeki en acil iş — yarın okulda hallet.
- [ ] **ARBİS kaydı** — sen ve danışmanın. tubitak.gov.tr üzerinden.
      Onay günler sürebilir; bugün başlat.
- [ ] **TYBS'de başvuruyu aç** — hangi alanların zorunlu olduğunu
      kendi gözünle gör. Boş bir başvuru açmak seni bağlamaz.
- [ ] Yüklenecek belge listesini TYBS'den **kâğıda yaz**. Bu plandakiyle
      karşılaştır, eksik varsa bana söyle.

---

## İŞ 1 — Projeyi öğren · ~11 saat · 14–20 Aralık

Ayrı bir belge: **`00_OGRENME_DEFTERI.docx`**

Yedi blok. Her blok sonunda bir **DEFTERE YAZ** kutusu var; o kutular
doğrudan beyanı oluşturuyor. Burada tekrarlamıyorum — deftere bak.

Önerilen dağılım:

| Gün | Blok | Süre |
|---|---|---|
| 14 Ara Pzt | Blok 0 + 1 · Kosinör | 1,5 sa |
| 15 Ara Sal | Blok 2 · ΔCCD | 1,5 sa |
| 16 Ara Çar | Blok 3 · Sağlamlık kontrolleri | 1,5 sa |
| 17 Ara Per | Blok 4 · Sayı doğrulama | 1 sa |
| 18 Ara Cum | Blok 5 · **Kendi analizin** ⭐ | 2 sa |
| 19 Ara Cmt | Blok 6 · Kaynak okuma | 2,5 sa |
| 20 Ara Paz | Blok 7 · Beyanı yaz | 45 dk |

- [ ] Blok 0–7 tamamlandı
- [ ] `code/ogren_03_esik.py` yazıldı ve çalıştı
- [ ] "İnsan müdahalesi" alanı dolduruldu
- [ ] ⚠ uyarı kutusu rapordan silindi

---

## İŞ 2 — "Konunun ortaya çıkışı" · 1 saat · 21 Aralık

Rehber, jürinin puanladığı bölümleri **adıyla** sayıyor:

> *proje probleminin açıkça ifadesi, proje probleminin/konusunun **ortaya
> çıkışı**, mevcut araştırmalardan farkı, sonuçlarının açık ifadesi,
> uygulanabilirliği*

Raporda beşinin dördü var. **"Ortaya çıkışı" yok** — ve bunu senden
başkası yazamaz.

- [ ] 3–4 cümle yaz: ne okuyordun, seni ne şaşırttı, bunun sınanabilir
      olduğunu nasıl düşündün
- [ ] GİRİŞ bölümünün başına ekle

**Dikkat — yer sorunu:** rapor **20/20 sayfa**, sınırda. Bunu eklemek için
yer açman gerekiyor. En kolayı: EKLER listesini rapordan çıkarıp TYBS'de
**EK BELGELER** kısmına ayrı yüklemek. Rehber 3.3 bunu açıkça izin
veriyor. İstersen bu düzenlemeyi ben yapayım — yalnızca yer açar, metne
dokunmaz.

---

## İŞ 3 — Raporu kendi cümlelerinle yaz · 10–15 saat · 21–28 Aralık

**Listedeki en uzun iş. Atlanamaz.** Jüri intihal yazılımı kullanıyor;
ayrıca kendi yazmadığın metni sunumda savunman çok zor.

Yöntem: taslağı **kapat**, bölümü oku, kapat, kendi cümlelerinle yaz.
Cümle cümle çevirme — anladığını anlat.

| Gün | Bölüm | Süre |
|---|---|---|
| 21 Ara | GİRİŞ + AMAÇ | 2,5 sa |
| 22 Ara | YÖNTEM (en teknik bölüm) | 3 sa |
| 23 Ara | BULGULAR — yorum **yok**, yalnız sayı | 2,5 sa |
| 26 Ara | SONUÇ VE TARTIŞMA | 2,5 sa |
| 27 Ara | ÖZET (en son yazılır) + ÖNERİLER | 1,5 sa |
| 28 Ara | Baştan sona oku, tutarlılık | 1,5 sa |

- [ ] Altı bölüm de kendi cümlelerimle yazıldı
- [ ] Sayılar değişmedi (tablolardan kontrol et)
- [ ] Hâlâ 20 sayfanın altında

**Kural:** sayıları değiştirme. Anlatımı senin, sayılar verinin.

---

## İŞ 4 — Poster · 4 saat · 29–30 Aralık

`2_POSTER/POSTER_METNI.md` metni hazır; **tasarım yok.**

Rehberdeki kurallar (Şekil 2, Bölüm 3.5):

- [ ] Zorunlu başlıklar: Özet · Giriş · Yöntem · Bulgular · Sonuç ve
      Tartışma · Öneriler · Kaynaklar
- [ ] Başlıklar **aynı renk, aynı yazı tipi, aynı boyut**
- [ ] Uzaktan okunacak punto
- [ ] Uzun paragraf yerine şekil ve grafik
- [ ] Aynı ifadeyi tekrarlama
- [ ] Boyutu okulundan / bölge koordinatörlüğünden **teyit et** (A0 varsayma)

Şekiller `3_SEKILLER/` içinde hazır, 300 dpi.

---

## İŞ 5 — Sözlü sunum · 3 saat · 31 Aralık – 2 Ocak

Bölge aşamasında **ön değerlendirme puanının yalnızca %30'u** taşınıyor.
Kalan puan o gün, senin ağzından çıkıyor. Danışmanın müdahale edemiyor.

- [ ] En fazla **10 dakikalık** sunum hazırla
- [ ] Defterdeki 16 jüri sorusunu **sesli** cevapla
- [ ] En az bir kişiye prova yap, süreyi tut
- [ ] En zor üç soruya hazırlan:
      - Negatif kontrol kendi sonucunuzu çürüttü — o hâlde ne buldunuz?
      - Bu projeyi siz mi yaptınız? Yapay zekâyı ne kadar kullandınız?
      - Sonuçlar hastada kullanılabilir mi?

Üçüncüsünün cevabı net olmalı: **hayır, bu tıbbi tavsiye değildir.**

---

## İŞ 6 — Teslim · 3 Ocak

**4 Ocak'a bırakma.** Sistem son gün yoğun olur.

- [ ] Raporu son kez oku — sayfa sayısı, başlık, özet, kaynaklar
- [ ] `~/tubitak-kronoterapi/calistir.sh 15` ile `.docx`'i yenile
- [ ] PDF'e çevir, **PDF'i** yükle
- [ ] EK BELGELER'i yükle (`4_EK_BELGELER/` — 24 dosya + etkileşimli araç klasörü)
- [ ] Yapay Zekâ Beyanı'nı **son kez oku** — yazdığın her cümle doğru mu?
- [ ] Danışman onayını al
- [ ] Gönder
- [ ] Onay ekranının ekran görüntüsünü al

---

## TAKVİM ÖZETİ

| Tarih | İş |
|---|---|
| 13 Ara Paz | Danışman · ARBİS · TYBS |
| 14–20 Ara | Öğrenme defteri (7 blok) |
| 21 Ara | Konunun ortaya çıkışı |
| 21–28 Ara | Raporu kendi cümlelerinle yaz |
| 29–30 Ara | Poster |
| 31 Ara – 2 Oca | Sunum provası |
| 3 Oca | **Teslim** |
| 4 Oca 17:30 | Son an — buraya bırakma |

---

## BANA NE SORABİLİRSİN

**Sorabilirsin:** bir kavramı anlat, kodumdaki hatayı göster, cevabım doğru
mu kontrol et, raporu biçimlendir, yer aç, şekil üret, sayıları doğrula.

**Soramazsın:** defterdeki soruları cevapla, Blok 5'in kodunu yaz, raporu
senin yerine yeniden yaz, beyanı doldur.

Bu ayrım keyfî değil: beyanda yazdığın her cümlenin doğru olması gerekiyor.
