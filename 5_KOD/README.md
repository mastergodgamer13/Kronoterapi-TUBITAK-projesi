# Kemoterapi İlaç Genlerinin Sirkadiyen Ritimleri ve Tedavi Zamanlaması

**TÜBİTAK 2204-A Lise Öğrencileri Araştırma Projeleri Yarışması — Biyoloji**

Kemoterapi ilaçlarının hedef ve metabolizma genlerinin 24 saatlik ifade
ritimlerinden normal doku için tedavi zamanlama pencereleri öngörmek ve
tümörlerde sirkadiyen saatin bozulup bozulmadığını ölçmek.

- 📄 **Rapor (TÜBİTAK biçiminde):** [`docs/PROJE_RAPORU.docx`](docs/PROJE_RAPORU.docx)
  — Times New Roman 12 pt, 2,5 cm kenar boşluk, tek aralık, iki yana yaslı;
  şekiller gömülü; 17/20 sayfa
- 📄 **Rapor (kaynak metin):** [`docs/PROJE_RAPORU.md`](docs/PROJE_RAPORU.md)
- 🖼 **Poster metni:** [`docs/POSTER_METNI.md`](docs/POSTER_METNI.md)
- 📊 **Şekiller:** [`figures/`](figures/) (PNG + vektörel PDF)
- 📋 **Tüm sonuç tabloları:** [`results/`](results/)

---

## Ana bulgular

| # | Hipotez | Sonuç |
|---|---|---|
| H1 | İlaç genleri rastgele genlerden daha sık ritmiktir | ✅ **Doğrulandı** — 5 dokuda 1,8–3,1 kat zenginleşme (q < 0,05) |
| H2 | Öngörülen saatler literatürle uyumludur | ⚠️ **Büyük ölçüde desteklenmedi** — 4 çapadan yalnızca 5-FU açık isabet (1,0 sa); çapalar zayıf olduğundan bu bir doğrulama değil, keşifsel karşılaştırmadır |
| H3 | Tümörde saat örüntüsü bozuktur | ✅ **Doğrulandı** — 11/11 kanserde ΔCCD > 0, p = 6,9×10⁻⁵ |
| H4 | Bu bozulma ilaç genlerine özgüdür | ❌ **Reddedildi** — arka plandan ayırt edilemiyor (p = 0,70) |

**Sağlamlık kontrolleri**

| Kontrol | Sonuç |
|---|---|
| ΔCCD örneklem yanlılığı | ✅ Tümörler normal sayısına indirilince 11/11 hâlâ pozitif; değerler **büyüyor** (+0,113) — yanlılık bulgunun aleyhine çalışıyor |
| Hücre karışımı (bağışıklık/stroma) | ✅ ΔCCD ile anlamlı ilişki yok (r = −0,21 ve −0,06) |
| İkinci ritim yöntemi (JTK benzeri) | ⚠️ H1'in **yönü** sağlam (5 dokunun 4'ü), **kat değerleri** uyuşmuyor (r = +0,32) |
| V(t) negatif kontrolü | ❌ 29 çiftin hiçbiri eşleştirilmiş rastgele kümelerden ayrılmıyor — V(t) ilaca özgü değil |
| Güç analizi | Tavan etkisi testinin gücü %45; %80 için 22 kohort gerekir |
| Tür çevirisinin sınanması | ✅ `(CT−5)` varsayımı **ampirik olarak doğrulandı** — insan korteksi verisinde en iyi kayma 5,88 sa (0,88 sa hata); gen düzeyinde ~2,5 sa saçılma |

---

## Veri kaynakları

Tüm veriler halka açıktır. Hiçbir hayvan veya insan deneyi yapılmamıştır.

| Veri | Erişim | Boyut |
|---|---|---|
| Fare 12-organ sirkadiyen atlası | GEO [GSE54650](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE54650) | 288 örnek (12 organ × 24 zaman noktası) |
| Platform anotasyonu | GEO [GPL6246](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GPL6246) | 35 556 prob |
| TCGA tümör/normal ifade | [UCSC Xena](https://xenabrowser.net/) | 16 kohort, ~300 MB |
| Gen sembolü doğrulaması | [HGNC REST](https://rest.genenames.org/) | 85 gen, 85/85 onaylı |
| İlaç–gen ilişkisi doğrulaması | [DGIdb](https://dgidb.org/) | 115 kayıt, 69'u (%60) doğrulandı |
| İnsan sirkadiyen verisi (ölüm saati kayıtlı) | GEO [GSE71620](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE71620) | insan prefrontal korteksi, tür çevirisinin sınanması |

---

## Yeniden üretme

### En kolay yol — tek komut

```bash
./calistir.sh
```

Python ortamını kendi kurar, paketleri yükler ve 10 adımı sırayla
çalıştırır. Bir adım başarısız olursa nerede kaldığını ve nasıl devam
edeceğini söyler.

| Komut | Ne yapar |
|---|---|
| `./calistir.sh` | Baştan sona hepsini çalıştırır |
| `./calistir.sh liste` | Adımları ve hangilerinin bitmiş olduğunu gösterir |
| `./calistir.sh 3` | Sadece 3. adımı çalıştırır |
| `./calistir.sh 3 7` | 3'ten 7'ye kadar çalıştırır |
| `./calistir.sh kurulum` | Sadece Python ortamını kurar |
| `./calistir.sh temizle` | Üretilen çıktıları siler (ham veri kalır) |

### Öğrenme betikleri

Hattın kodu hızlı olsun diye vektörleştirilmiştir ve okuması zordur.
Bu iki betik aynı hesabı **tek bir gen / tek bir kohort** için, her ara
adımı yazdırarak yapar ve sonunda hattın sonucuyla karşılaştırır:

```bash
./.venv/bin/python code/ogren_01_kosinor.py Dbp Liver    # kosinör regresyonu
./.venv/bin/python code/ogren_02_ccd.py LIHC             # CCD ve ΔCCD
```

İçlerinde `SORU` ile işaretli yerler vardır; jüri tam oraları sorar.

### Adım adım (elle)


### Gereksinimler

Python 3.11+ ve internet bağlantısı. Yaklaşık 350 MB veri indirilir.

```bash
cd tubitak-kronoterapi
python3 -m venv .venv
./.venv/bin/pip install pandas numpy scipy matplotlib statsmodels requests openpyxl
```

### Çalıştırma

Betikler **sırayla** çalıştırılmalıdır; her biri bir öncekinin çıktısını
kullanır.

```bash
bash code/00_download.sh              # ~10 dk  verileri indirir
./.venv/bin/python code/01_prepare_mouse.py    # ~2 dk   ifade matrisini hazırlar
./.venv/bin/python code/02_cosinor.py          # ~1 dk   24 sa ritim analizi
./.venv/bin/python code/03_timing_windows.py   # ~1 dk   zenginleşme + V(t) pencereleri
./.venv/bin/python code/04_tcga_ccd.py         # ~25 dk  tümörde saat bozulması (permütasyon)
./.venv/bin/python code/05_coupling.py         # ~15 dk  saat–ilaç geni bağlantısı
./.venv/bin/python code/06_integrate.py        # ~5 sn   entegrasyon
./.venv/bin/python code/07_figures.py          # ~1 dk   7 şekil (PNG + PDF)
./.venv/bin/python code/08_verify_panel.py     # ~3 dk   panel → HGNC + DGIdb
./.venv/bin/python code/10_saglamlik.py        # ~12 dk  örneklem yanlılığı, infiltrasyon, güç
./.venv/bin/python code/11_negatif_kontrol.py  # ~2 dk   V(t) negatif kontrolü
./.venv/bin/python code/12_ilac_siralamasi.py  # ~5 sn   kronoterapi adaylığı sıralaması
./.venv/bin/python code/13_jtk_capraz.py       # ~6 dk   ikinci ritim yöntemi
./.venv/bin/python code/14_insan_faz.py        # ~3 dk   insan faz verisi (internet)
./.venv/bin/python code/09_make_docx.py        # ~5 sn   TÜBİTAK biçiminde .docx
```

Rastgelelik içeren adımlarda sabit tohum kullanıldığı için sonuçlar
tekrarlanabilirdir.

---

## Dosya düzeni

```
tubitak-kronoterapi/
├── code/
│   ├── 00_download.sh          veri indirme
│   ├── 01_prepare_mouse.py     GSE54650 → gen × örnek log2 matrisi
│   ├── 02_cosinor.py           kosinör regresyonu, genlik/akrofaz/FDR
│   ├── 03_timing_windows.py    zenginleşme testi, Rayleigh, V(t), pencereler
│   ├── 04_tcga_ccd.py          CCD / ΔCCD, permütasyon testleri
│   ├── 05_coupling.py          saat–ilaç geni bağlantı gücü + arka plan kontrolü
│   ├── 06_integrate.py         ΔCCD ↔ bağlantı kaybı ilişkisi
│   ├── 07_figures.py           tüm şekiller
│   ├── 08_verify_panel.py      paneli HGNC ve DGIdb ile doğrular
│   ├── 09_make_docx.py         markdown → TÜBİTAK biçimli .docx
│   ├── 10_saglamlik.py         örneklem yanlılığı, hücre karışımı, güç analizi
│   ├── 11_negatif_kontrol.py   V(t) için eşleştirilmiş rastgele gen kümeleri
│   ├── 12_ilac_siralamasi.py   kronoterapi adaylığı skoru
│   ├── 13_jtk_capraz.py        sıra temelli ikinci ritim yöntemi
│   ├── 14_insan_faz.py         insan faz verisi, tür çevirisinin sınanması
│   ├── 16_plan_docx.py         çalışma planı → işaretlenebilir .docx
│   ├── 17_web_veri.py          etkileşimli araç için veri paketi
│   ├── ogren_01_kosinor.py     öğretici: kosinör adım adım
│   └── ogren_02_ccd.py         öğretici: ΔCCD adım adım
├── data/
│   ├── gene_panel.csv          ⭐ el ile derlenen 18 ilaç / 115 ilaç–gen kaydı
│   ├── clock_genes.csv         ⭐ 23 sirkadiyen saat geni
│   └── raw/                    indirilen ham veriler (sürüm kontrolünde değil)
├── results/                    tüm ara ve nihai tablolar
│   ├── cosinor_all.tsv.gz      226 172 gen × doku ritim testi
│   ├── cosinor_panel.tsv       panel genlerinin ritim parametreleri
│   ├── A_zenginlesme.tsv       H1 sonuçları
│   ├── C_zamanlama_penceresi.tsv  H2 sonuçları
│   ├── D_ccd.tsv               H3 sonuçları
│   ├── E_baglanti_*.tsv        H4 sonuçları
│   ├── H_saglamlik.tsv         örneklem yanlılığı + infiltrasyon
│   ├── I_negatif_kontrol.tsv   V(t) negatif kontrolü
│   ├── J_ilac_siralamasi.tsv   kronoterapi adaylığı skorları
│   ├── K_jtk_capraz.tsv        iki ritim yönteminin karşılaştırması
│   ├── L_insan_faz.tsv         insan korteksi saat geni fazları
│   └── 03_rapor.txt … 14_rapor.txt   her adımın metin raporu
├── figures/                    sekil1–6 + ek5 (PNG 300 dpi + PDF vektörel)
├── web/                        etkileşimli araç (tarayıcıda çalışır)
│   ├── index.html              tek sayfa; Three.js CDN'den yüklenir
│   └── veri/                   15 JSON, 9,0 MB (17_web_veri.py üretir)
└── docs/
    ├── PROJE_RAPORU.md
    ├── PROJE_RAPORU.docx       TÜBİTAK biçimli, 20/20 sayfa
    ├── CALISMA_PLANI.docx      öğrenci çalışma planı
    └── POSTER_METNI.md
```

⭐ = el ile derlenen, projeye özgü veri. Diğer her şey kodla üretilir.

---

## Etkileşimli araç

`web/` altındaki tek sayfalık araç, `results/` tablolarından üretilen JSON
paketini okur ve tarayıcıda çalışır. Yeni bir hesap yapmaz; yayımlanmış
sayıları gösterir.

```bash
./.venv/bin/python code/17_web_veri.py     # veri paketini üret
python3 -m http.server 8000 --directory web
# tarayıcıda: http://127.0.0.1:8000
```

Beş görünüm: üç boyutlu faz bulutu (27 098 ritmik kayıt; açı akrofaz,
yarıçap genlik, yükseklik doku), ritim kâşifi (21 069 gen × 12 doku kosinör
eğrisi), V(t) hesaplayıcı (genler tek tek kapatılabilir; her sonucun yanında
o çiftin negatif kontrolü), tümörde saat (11 kohort ΔCCD) ve zenginleşme.

Üç boyutlu çizim için WebGL gerekir; açılamazsa sayfa aynı sayıları tablo
olarak sunar. Başlıktaki **Sade / 3B tam** anahtarı derinlik efektlerini
yönetir; hareketi azaltma tercihi açık olan tarayıcılarda varsayılan
**Sade**'dir.

---

## Yöntem özeti

**Ritim analizi.** Her gen × doku için
`y(t) = M + A·cos(2π(t−φ)/24)` kosinör modeli doğrusal regresyonla çözüldü.
Anlamlılık F testi (df 2, 21) + Benjamini-Hochberg FDR. Ritmik ölçütü:
q < 0,05 **ve** tepe/dip kat farkı ≥ 1,2.

**Hassasiyet skoru.** `V(t) = ortalama(w·A·cos(2π(t−φ)/24))`; ilacın etkisini
artıran roller için w = +1 (hedef, aktivasyon, alım, kofaktör), azaltan roller
için w = −1 (inaktivasyon, atılım, detoks, DNA onarımı). En güvenli saat
V(t)'nin minimumudur.

**CCD / ΔCCD.** Shilts, Chen & Hughey (2018, *PeerJ* 6:e4327) yönteminin
uyarlaması. 12 çekirdek saat geninin Spearman eş-ifade matrisi; referans fare
12 organından Fisher-z ortalamasıyla kuruldu (eğitim/test ayrımı korundu).
CCD = alt üçgen vektörler arası Öklid uzaklığı. ΔCCD = CCD(tümör) −
CCD(normal). 1000 permütasyon, Phipson–Smyth p değeri.

**Bağlantı gücü.** Bir genin 12 saat geniyle ortalama |Spearman ρ| değeri.
Tümör örnekleri normal sayısına eşitlenerek 50 kez alt-örneklendi
(küçük örneklem yanlılığını gidermek için); 500 rastgele gen arka plan
kontrolü olarak kullanıldı.

---

## Sınırlılıklar

Bu bir **biyoinformatik hipotez üretme** çalışmasıdır. mRNA düzeyi protein
etkinliğine eşit değildir; V(t) ölçülmüş toksisite değil bir vekildir; fare→insan
saat çevirisi ±3 saat belirsizlik taşır; atlasta kemik iliği, bağırsak ve sinir
dokusu bulunmamaktadır.

> **Buradaki hiçbir öngörü tıbbi tavsiye değildir.** Kemoterapi zamanlaması
> yalnızca hekim kararıyla değiştirilebilir.

---

## Kaynaklar

Tam liste raporun 5. bölümündedir. Temel kaynaklar:

- Zhang R ve ark. *PNAS* 2014;111(45):16219–16224.
- Shilts J, Chen G, Hughey JJ. *PeerJ* 2018;6:e4327.
- Lévi F ve ark. *J Natl Cancer Inst* 1994;86(21):1608–1617.
- Oda M ve ark. *Mol Pharmacol* 2014;85(5):715–722.
- Yang Y ve ark. *PNAS* 2018;115(21):E4777–E4785.
