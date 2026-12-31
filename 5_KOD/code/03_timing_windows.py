#!/usr/bin/env python3
"""
03 - Normal dokuda tedavi zamanlama penceresinin hesaplanmasi

Uc analiz:
  (A) Zenginlesme testi : Ilac hedef/metabolizma genleri, genom genelinden daha
      sik ritmik mi? (Fisher'in kesin testi, doku basina, BH-FDR)
  (B) Faz kumelenmesi   : Panel genlerinin akrofazlari belirli saatlerde
      kumeleniyor mu? (Rayleigh testi, dairesel istatistik)
  (C) Hassasiyet skoru  : Her ilac x normal doku icin saate bagli
      "normal doku hassasiyet skoru" V(t) ve en guvenli uygulama penceresi.

V(t) tanimi
-----------
Her gen icin kosinor uyumunun mesordan sapmasi:
      f_g(t) = A_g * cos( 2*pi*(t - phi_g) / 24 )        [log2 birimi]
Gen rolune gore isaret:
      w_g = +1  -> ifadesi arttiginda ilac etkisi/birikimi ARTAR
                   (hedef, aktivasyon, alim, kofaktor)
      w_g = -1  -> ifadesi arttiginda ilac etkisi/birikimi AZALIR
                   (inaktivasyon, atilim, detoks, DNA onarimi)
      V(t) = ortalama( w_g * f_g(t) )  (yalnizca ritmik genler, q<0.05)

V(t) buyukse normal doku o saatte ilaca daha hassastir; V(t) kucukse
daha korunakli olmasi beklenir. En uygun uygulama saati t* = argmin V(t).

UYARI: V(t) transkript duzeyinde bir VEKILdir (proxy), olculmus toksisite
degildir. Hipotez uretmek icindir; dogrulama icin yayinlanmis kronotoksisite
bulgulariyla karsilastirilir (bkz. 'dogrulama' bolumu).

Fare (gececi) -> insan (gunduzcu) zaman cevirisi
-----------------------------------------------
Farede aktivite baslangici CT12, insanda ~saat 07:00 kabul edilir:
      insan_saati = (CT - 12 + 7) mod 24 = (CT - 5) mod 24
"""
import os

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
DATA = os.path.join(ROOT, "data")

ARTIRAN = {"hedef", "aktivasyon", "alim", "kofaktor"}
AZALTAN = {"inaktivasyon", "atilim", "detoks", "DNA onarimi"}

TOKS_DOKU = ["Liver", "Kidney", "Heart", "Lung", "Muscle"]
DOKU_TR = {"Liver": "karaciger", "Kidney": "bobrek", "Heart": "kalp",
           "Lung": "akciger", "Muscle": "iskelet kasi", "Adrenal": "adrenal",
           "Aorta": "aort", "BrownFat": "kahverengi yag",
           "WhiteFat": "beyaz yag", "Brainstem": "beyin sapi",
           "Cerebellum": "beyincik", "Hypothalamus": "hipotalamus"}

GRID = np.arange(0, 24, 0.25)
# Guvenli pencere toleransi (log2 birimi); 0.1 log2 ~ %7 net maruziyet sapmasi
TOLERANS = 0.10


def ct_to_insan(ct):
    """Fare CT -> esdeger insan saati (gececi/gunduzcu cevirisi)."""
    return (np.asarray(ct, dtype=float) - 5.0) % 24.0


def saat_str(h):
    h = float(h) % 24
    return "%02d:%02d" % (int(h), int(round((h - int(h)) * 60)) % 60)


def rayleigh(fazlar_saat, period=24.0):
    """
    Rayleigh testi: dairesel olarak dagilmis fazlarin kumelenmesi.
    Dondurur: R (0-1 arasi kumelenme gucu), ortalama faz, p degeri.
    """
    a = np.asarray(fazlar_saat, dtype=float)
    a = a[np.isfinite(a)]
    n = a.size
    if n < 3:
        return np.nan, np.nan, np.nan, n
    th = 2 * np.pi * a / period
    C, S = np.cos(th).mean(), np.sin(th).mean()
    R = np.hypot(C, S)
    mu = (np.arctan2(S, C) * period / (2 * np.pi)) % period
    # Zar (1999) yaklasimi
    Z = n * R ** 2
    p = np.exp(np.sqrt(1 + 4 * n + 4 * (n ** 2 - Z ** 2)) - (1 + 2 * n))
    return R, mu, min(p, 1.0), n


def bh(p):
    p = np.asarray(p, float)
    n = p.size
    o = np.argsort(p)
    adj = p[o] * n / np.arange(1, n + 1)
    adj = np.minimum.accumulate(adj[::-1])[::-1]
    out = np.empty(n)
    out[o] = np.clip(adj, 0, 1)
    return out


# ---------------------------------------------------------------- yukleme
allres = pd.read_csv(os.path.join(RES, "cosinor_all.tsv.gz"), sep="\t")
panel = pd.read_csv(os.path.join(DATA, "gene_panel.csv"))
panel = panel.assign(gen_fare=panel["gen_fare"].str.split(";")).explode("gen_fare")
panel["gen_fare"] = panel["gen_fare"].str.strip()
pan = panel.merge(allres, on="gen_fare", how="inner")

rapor = []


def yaz(s=""):
    print(s)
    rapor.append(str(s))


# ================================================== (A) ZENGINLESME TESTI
yaz("=" * 78)
yaz("(A) ILAC GENLERININ RITMIKLIK ZENGINLESMESI")
yaz("=" * 78)
yaz("Soru: Kemoterapi hedef/metabolizma genleri, ayni dokuda ifade edilen")
yaz("      genlerin genelinden daha sik 24 saatlik ritim gosteriyor mu?")
yaz("Test: Fisher'in kesin testi (tek yonlu, zenginlesme), BH-FDR duzeltmesi")
yaz()

satir = []
panel_genler = set(panel["gen_fare"])
for doku, s in allres.groupby("doku"):
    ps = s[s["gen_fare"].isin(panel_genler)]
    gs = s[~s["gen_fare"].isin(panel_genler)]
    a, b = int(ps["ritmik"].sum()), int((~ps["ritmik"]).sum())
    c, d = int(gs["ritmik"].sum()), int((~gs["ritmik"]).sum())
    if a + b < 10:
        continue
    orr, p = stats.fisher_exact([[a, b], [c, d]], alternative="greater")
    satir.append(dict(doku=doku, doku_tr=DOKU_TR.get(doku, doku),
                      panel_ritmik=a, panel_n=a + b,
                      panel_yuzde=100 * a / (a + b),
                      genom_yuzde=100 * c / (c + d),
                      odds_orani=orr, p=p))
enr = pd.DataFrame(satir)
enr["q_FDR"] = bh(enr["p"].to_numpy())
enr = enr.sort_values("p")
enr.to_csv(os.path.join(RES, "A_zenginlesme.tsv"), sep="\t", index=False,
           float_format="%.4g")
yaz(enr.to_string(index=False, float_format=lambda x: "%.3g" % x))
yaz()
anl = enr[enr["q_FDR"] < 0.05]
yaz("-> %d/%d dokuda anlamli zenginlesme (q<0.05): %s"
    % (len(anl), len(enr), ", ".join(anl["doku_tr"])))
yaz()

# Rol bazinda zenginlesme (toksisite dokulari birlestirilmis)
yaz("Rol bazinda ritmik gen orani (karaciger + bobrek + kalp + akciger):")
sub = pan[pan["doku"].isin(TOKS_DOKU[:4])]
rol = (sub.drop_duplicates(["gen_fare", "doku", "rol"])
       .groupby("rol")
       .agg(n=("ritmik", "size"), ritmik=("ritmik", "sum"),
            yuzde=("ritmik", lambda s: 100 * s.mean()),
            ortalama_kat=("tepe_dip_kat", "mean"))
       .sort_values("yuzde", ascending=False))
yaz(rol.to_string(float_format=lambda x: "%.3g" % x))
rol.to_csv(os.path.join(RES, "A_rol_bazinda.tsv"), sep="\t",
           float_format="%.4g")
yaz()

# ================================================== (B) FAZ KUMELENMESI
yaz("=" * 78)
yaz("(B) AKROFAZ KUMELENMESI (Rayleigh testi)")
yaz("=" * 78)
yaz("Soru: Ritmik ilac genlerinin tepe saatleri rastgele mi dagiliyor, yoksa")
yaz("      gunun belirli bir diliminde mi kumeleniyor?")
yaz()
sat = []
for doku in TOKS_DOKU:
    s = pan[(pan["doku"] == doku) & pan["ritmik"]].drop_duplicates("gen_fare")
    R, mu, p, n = rayleigh(s["akrofaz_CT"])
    if not np.isfinite(R):
        continue
    sat.append(dict(doku=doku, doku_tr=DOKU_TR[doku], n_ritmik_gen=n,
                    R=R, ortalama_akrofaz_CT=mu,
                    esdeger_insan_saati=saat_str(ct_to_insan(mu)), p=p))
ray = pd.DataFrame(sat)
if len(ray):
    ray["q_FDR"] = bh(ray["p"].to_numpy())
    ray.to_csv(os.path.join(RES, "B_rayleigh.tsv"), sep="\t", index=False,
               float_format="%.4g")
    yaz(ray.to_string(index=False, float_format=lambda x: "%.3g" % x))
yaz()

# ======================================= (C) HASSASIYET SKORU VE PENCERE
yaz("=" * 78)
yaz("(C) NORMAL DOKU HASSASIYET SKORU V(t) VE GUVENLI UYGULAMA PENCERESI")
yaz("=" * 78)
yaz("V(t) = ortalama( w_g * A_g * cos(2*pi*(t - phi_g)/24) ),  w = +1/-1")
yaz("  w=+1 : hedef, aktivasyon, alim, kofaktor  (ifade artisi etkiyi artirir)")
yaz("  w=-1 : inaktivasyon, atilim, detoks, DNA onarimi (etkiyi azaltir)")
yaz("Olcut: ritim saptanmis genler (q<0.05). Genlik esigi uygulanmaz; her gen")
yaz("kendi genligiyle agirliklandigindan duz genler skora zaten az katki verir.")
yaz()

kayit = []
egriler = {}
# V(t) icin olcut: ritim saptanmis olmasi (q<0.05). Genlik esigi
# uygulanmaz; cunku her gen kendi genligiyle agirliklandigindan duz genler
# skora zaten cok az katki verir. Bu, ilac basina gen sayisini artirir.
V_Q_ESIK = 0.05
MIN_GEN = 3
for (ilac, doku), s in pan.groupby(["ilac", "doku"]):
    s = s[s["q_FDR"] < V_Q_ESIK].drop_duplicates("gen_fare")
    if len(s) < MIN_GEN:
        continue
    w = s["rol"].map(lambda r: 1.0 if r in ARTIRAN else
                     (-1.0 if r in AZALTAN else 0.0)).to_numpy()
    A = s["genlik_log2"].to_numpy()
    ph = s["akrofaz_CT"].to_numpy()
    F = A[:, None] * np.cos(2 * np.pi * (GRID[None, :] - ph[:, None]) / 24.0)
    V = (w[:, None] * F).mean(axis=0)
    i_min, i_max = int(np.argmin(V)), int(np.argmax(V))
    aralik = V[i_max] - V[i_min]
    # Guvenli pencere: V(t), en iyi degerin en fazla TOLERANS kadar uzerinde
    # oldugu saatler. Mutlak tolerans kullanmak onemli: oransal bir esik saf
    # kosinus egrisinde her zaman 8 saat verir ve ilaclari ayirt etmez.
    # Genligi buyuk (ritmi guclu) ilaclarda pencere daralir.
    esik = V[i_min] + TOLERANS
    pencere_saat = float((V <= esik).sum() * (GRID[1] - GRID[0]))
    egriler[(ilac, doku)] = V
    kayit.append(dict(
        ilac=ilac, doku=doku, doku_tr=DOKU_TR.get(doku, doku),
        n_ritmik_gen=len(s),
        en_guvenli_CT=GRID[i_min], en_riskli_CT=GRID[i_max],
        en_guvenli_insan_saati=saat_str(ct_to_insan(GRID[i_min])),
        en_riskli_insan_saati=saat_str(ct_to_insan(GRID[i_max])),
        zamanlama_kaldiraci_log2=aralik,
        zamanlama_kat_farki=2 ** aralik,
        guvenli_pencere_saat=pencere_saat,
        genler=";".join(sorted(s["gen_fare"]))))

win = pd.DataFrame(kayit)
win = win.sort_values("zamanlama_kaldiraci_log2", ascending=False)
win.to_csv(os.path.join(RES, "C_zamanlama_penceresi.tsv"), sep="\t",
           index=False, float_format="%.4g")
np.save(os.path.join(RES, "C_Vt_egrileri.npy"),
        {"grid": GRID, "egriler": egriler}, allow_pickle=True)

yaz("Toksisite acisindan kritik dokularda, zamanlama kaldiraci en buyuk")
yaz("ilac-doku ciftleri (ilk 20):")
yaz()
gos = win[win["doku"].isin(TOKS_DOKU)].head(20)
yaz(gos[["ilac", "doku_tr", "n_ritmik_gen", "en_guvenli_CT",
         "en_guvenli_insan_saati", "en_riskli_insan_saati",
         "zamanlama_kat_farki", "guvenli_pencere_saat"]]
    .to_string(index=False, float_format=lambda x: "%.3g" % x))
yaz()

# --------------------------------------------- her ilac icin ozet oneri
yaz("-" * 78)
yaz("Ilac basina, hedef toksisite dokusunda onerilen uygulama saati")
yaz("-" * 78)
hedef_doku = {
    "5-Florourasil": "Liver", "Kapesitabin": "Liver", "Sisplatin": "Kidney",
    "Oksaliplatin": "Liver", "Karboplatin": "Kidney", "Doksorubisin": "Heart",
    "Irinotekan": "Liver", "Etoposid": "Liver", "Siklofosfamid": "Liver",
    "Gemsitabin": "Liver", "Sitarabin": "Liver", "Metotreksat": "Kidney",
    "Paklitaksel": "Liver", "Dosetaksel": "Liver",
    "6-Merkaptopurin": "Liver", "Vinkristin": "Liver",
    "Bleomisin": "Lung", "Temozolomid": "Liver",
}
sat = []
for ilac, d in hedef_doku.items():
    r = win[(win["ilac"] == ilac) & (win["doku"] == d)]
    if len(r) == 0:
        sat.append(dict(ilac=ilac, doku_tr=DOKU_TR.get(d, d),
                        durum="yetersiz ritmik gen (<3)"))
        continue
    r = r.iloc[0]
    sat.append(dict(ilac=ilac, doku_tr=r["doku_tr"],
                    n_ritmik_gen=r["n_ritmik_gen"],
                    onerilen_CT=r["en_guvenli_CT"],
                    onerilen_insan_saati=r["en_guvenli_insan_saati"],
                    kacinilacak_insan_saati=r["en_riskli_insan_saati"],
                    kat_farki=r["zamanlama_kat_farki"],
                    pencere_saat=r["guvenli_pencere_saat"],
                    durum="ok"))
oner = pd.DataFrame(sat)
oner.to_csv(os.path.join(RES, "C_ilac_onerileri.tsv"), sep="\t", index=False,
            float_format="%.4g")
yaz(oner.to_string(index=False, float_format=lambda x: "%.3g" % x))
yaz()

# ------------------------------------------------------------ dogrulama
yaz("=" * 78)
yaz("DOGRULAMA: ONGORULER ve YAYINLANMIS KRONOTOKSISITE CAPALARI")
yaz("=" * 78)
yaz("Onemli: capalar iki farkli turden gelir ve AYRI sekilde karsilastirilir.")
yaz("  - FARE capasi  : dogrudan CT olarak karsilastirilir (tur cevirisi YOK).")
yaz("                   Atlasin CT'si, saat geni fazlariyla ZT'ye denk dogrulandi.")
yaz("  - INSAN capasi : model CT'si once insan saatine cevrilir ((CT-5) mod 24).")
yaz("Esik: |fark| <= 6 saat 'uyumlu' sayildi. Bu esik ONCEDEN ve KEYFI olarak")
yaz("secilmistir (24 saatlik dongunun dortte biri); istatistiksel bir testi")
yaz("yoktur ve sonucu dogrudan etkiler.")
yaz()

# (ilac, doku, tur, capa, tip, kaynak, uyari)
CAPALAR = [
    ("5-Florourasil", "Liver", "insan", (4.0,), "nokta",
     "Levi ve ark. 1994 (JNCI 86:1608): kronomodule rejimde 5-FU pik "
     "infuzyon saati 04:00",
     "Bu saat, 5-FU icin bagimsiz olarak saptanmis 'en guvenli saat' degil; "
     "tum kombinasyonun ampirik olarak optimize edilmis rejim parametresidir."),
    ("Oksaliplatin", "Liver", "insan", (16.0,), "nokta",
     "Levi ve ark. 1994 (JNCI 86:1608): kronomodule rejimde oksaliplatin "
     "pik infuzyon saati 16:00",
     "Ayni uyari gecerli. Ayrica oksaliplatinin doz kisitlayici toksisitesi "
     "noropati ve diyaredir; atlasta sinir ve bagirsak dokusu yoktur."),
    ("Sisplatin", "Kidney", "fare", (14.0,), "nokta",
     "Oda ve ark. 2014 (Mol Pharmacol 85:715) ve bunu aktaran Akyel ve ark. "
     "2025 (J Biol Rhythms): ZT14'te bobrek klirensi daha yuksek, serum "
     "platin AUC'si daha dusuk; ZT2'ye gore daha az nefrotoksik",
     "Capa iki zaman noktasinin (ZT2 ve ZT14) karsilastirmasidir; tam egri "
     "degildir, dolayisiyla gercek optimum ZT14'ten kayik olabilir."),
    ("Doksorubisin", "Heart", "insan", (3.0, 11.0), "pencere",
     "Cardiovascular Research 2025 (121:2144) derlemesi: hayvan "
     "calismalarindan yola cikarak optimal uygulama penceresi 03:00-11:00 "
     "olarak ONERILMEKTEDIR",
     "Bu bir HIPOTEZDIR, dogrulanmis bir sonuc degildir; derleme, hayvan "
     "calismalari arasindaki yontem farkliliklarina dikkat ceker."),
]

ozet = []
for ilac, doku, tur, capa, tip, kaynak, uyari in CAPALAR:
    r = win[(win["ilac"] == ilac) & (win["doku"] == doku)]
    yaz("-" * 78)
    yaz("%s  (%s)   capa turu: %s" % (ilac, DOKU_TR[doku], tur.upper()))
    if len(r) == 0:
        yaz("   model ongorusu yok (yeterli ritmik gen bulunamadi)")
        ozet.append((ilac, None, "ongoru yok"))
        yaz()
        continue
    r = r.iloc[0]
    ct = r["en_guvenli_CT"]
    if tur == "fare":
        model_deger, birim = ct, "CT"
        capa_str = "ZT%.1f" % capa[0]
    else:
        model_deger, birim = ct_to_insan(ct), "saat"
        capa_str = (saat_str(capa[0]) if tip == "nokta"
                    else "%s-%s" % (saat_str(capa[0]), saat_str(capa[1])))

    if tip == "nokta":
        fark = abs((model_deger - capa[0] + 12) % 24 - 12)
    else:
        a, b = capa
        ic = ((model_deger - a) % 24) <= ((b - a) % 24)
        fark = 0.0 if ic else min(abs((model_deger - a + 12) % 24 - 12),
                                  abs((model_deger - b + 12) % 24 - 12))
    hukum = "UYUMLU" if fark <= 6 else "UYUMSUZ"
    if tip == "pencere" and 0 < fark:
        hukum += " (pencerenin %.1f sa disinda)" % fark

    gosterim = ("CT%.1f" % model_deger if birim == "CT" else saat_str(model_deger))
    yaz("   model ongorusu : %-8s   (ham deger CT%.1f)" % (gosterim, ct))
    yaz("   capa           : %-8s   %s" % (capa_str, "(pencere)" if tip == "pencere" else ""))
    yaz("   fark           : %.1f saat  ->  %s" % (fark, hukum))
    yaz("   skoru suruklenen genler (%d): %s"
        % (r["n_ritmik_gen"], r["genler"].replace(";", ", ")))
    yaz("   kaynak         : %s" % kaynak)
    yaz("   capa uyarisi   : %s" % uyari)
    yaz()
    ozet.append((ilac, fark, hukum))

yaz("=" * 78)
yaz("DOGRULAMANIN TOPLU SONUCU")
yaz("=" * 78)
uyumlu = [o for o in ozet if o[1] is not None and o[1] <= 6]
yaz("%d/%d capada |fark| <= 6 saat." % (len(uyumlu), len(ozet)))
for ilac, fark, hukum in ozet:
    yaz("   %-16s %s" % (ilac, "ongoru yok" if fark is None
                         else "%.1f sa  %s" % (fark, hukum)))
yaz()
yaz("YORUM: Dort capanin yalnizca biri (5-FU) acik bir isabettir.")
yaz("Doksorubisin, onerilen pencerenin hemen disindadir. Sisplatin ve")
yaz("oksaliplatin uyumsuzdur. Ayrica capalarin ucu zayiftir: ikisi ampirik")
yaz("rejim parametresi, biri yalnizca iki zaman noktasinin karsilastirmasi,")
yaz("biri dogrulanmamis bir derleme hipotezidir. Bu nedenle bu bolum bir")
yaz("DOGRULAMA degil, KESIFSEL BIR KARSILASTIRMA olarak degerlendirilmelidir.")
yaz()

with open(os.path.join(RES, "03_rapor.txt"), "w") as fh:
    fh.write("\n".join(rapor) + "\n")
print("\n[kaydedildi] results/A_zenginlesme.tsv, A_rol_bazinda.tsv, "
      "B_rayleigh.tsv,\n             C_zamanlama_penceresi.tsv, "
      "C_ilac_onerileri.tsv, 03_rapor.txt")
