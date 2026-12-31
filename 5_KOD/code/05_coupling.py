#!/usr/bin/env python3
"""
05 - Saat ile ilac geni arasindaki baglantinin tumorde kopmasi
     (projenin ozgun hipotezi)

Hipotez
-------
Kronoterapinin isleyebilmesi icin normal dokuda ilac hedef/metabolizma
genlerinin saat tarafindan kontrol edilmesi, tumorde ise bu kontrolun
zayiflamis olmasi gerekir. O zaman ilaci "normal dokunun korunakli oldugu"
saatte vermek, normal dokuyu korurken tumoru ayni olcude korumaz; yani
terapotik pencere genisler.

Olcut: "saat baglanti gucu"
    baglanti(g) = ortalama( |Spearman(g, s)| ),  s = 12 cekirdek saat geni
Her kohortta tumor ve normal icin ayri hesaplanir:
    d_baglanti(g) = baglanti_tumor(g) - baglanti_normal(g)

Iki kritik kontrol
------------------
1) ORNEK SAYISI DENGELEME: |rho| kucuk orneklemde yukari yonlu yanlidir.
   TCGA'da tumor sayisi normalden cok fazla oldugu icin bu, yapay bir fark
   uretir. Bu nedenle tumor ornekleri, normal ornek sayisina esit olacak
   sekilde 50 kez rastgele alt-orneklenir ve ortalama alinir.
2) ARKA PLAN KONTROLU: ayni islem 500 rastgele gen icin de yapilir. Ilac
   panelindeki dusus, rastgele genlerdeki dususten farkli mi? (Mann-Whitney)
   Bu, tumorlerdeki genel korelasyon yapisi degisiminden ayirmayi saglar.

Cikti: results/E_baglanti_kohort.tsv, results/E_baglanti_gen.tsv
"""
import glob
import os
import re

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
DATA = os.path.join(ROOT, "data")
TCGA = os.path.join(ROOT, "data", "raw", "tcga")

SAAT12 = ["ARNTL", "CLOCK", "NPAS2", "CRY1", "CRY2", "PER1", "PER2", "PER3",
          "NR1D1", "NR1D2", "DBP", "TEF"]
MIN_NORMAL = 30
N_ALT = 50          # alt-orneklem tekrari
N_ARKAPLAN = 500    # arka plan geni sayisi
RNG = np.random.default_rng(7)

KANSER_TR = {
    "BRCA": "meme", "LUAD": "akciger adeno", "LUSC": "akciger skuamoz",
    "LIHC": "karaciger", "KIRC": "bobrek (berrak)", "KIRP": "bobrek (papiller)",
    "THCA": "tiroid", "PRAD": "prostat", "COAD": "kolon", "STAD": "mide",
    "HNSC": "bas-boyun",
}


def rank(X):
    """Satir bazinda rank donusumu -> Pearson = Spearman."""
    return np.apply_along_axis(stats.rankdata, 1, X)


def baglanti(Xg, Xs):
    """
    Xg: (gen x ornek) ilgilenilen genler, Xs: (12 x ornek) saat genleri.
    Rank donusumlu veriler beklenir.
    Dondurur: (gen,) her gen icin 12 saat geniyle ortalama |korelasyon|.
    """
    A = Xg - Xg.mean(axis=1, keepdims=True)
    B = Xs - Xs.mean(axis=1, keepdims=True)
    sa = np.sqrt((A ** 2).sum(axis=1))
    sb = np.sqrt((B ** 2).sum(axis=1))
    with np.errstate(invalid="ignore", divide="ignore"):
        R = (A @ B.T) / np.outer(sa, sb)
    return np.nanmean(np.abs(R), axis=1)


def dengeli_baglanti(Xg, Xs, n_hedef, n_tekrar):
    """Tumor tarafini n_hedef ornege alt-orneklenerek ortalama baglanti."""
    n = Xg.shape[1]
    if n <= n_hedef:
        return baglanti(rank(Xg), rank(Xs))
    acc = np.zeros(Xg.shape[0])
    for _ in range(n_tekrar):
        idx = RNG.choice(n, n_hedef, replace=False)
        acc += baglanti(rank(Xg[:, idx]), rank(Xs[:, idx]))
    return acc / n_tekrar


# ------------------------------------------------------------- panel
panel = pd.read_csv(os.path.join(DATA, "gene_panel.csv"))
panel_genler = sorted(set(panel["gen_insan"]))

kohort_satir, gen_satir = [], []
print("Kohort bazinda saat-ilac geni baglanti analizi")
print("(tumor ornekleri normal sayisina alt-orneklendi, %d tekrar)\n" % N_ALT)

for path in sorted(glob.glob(os.path.join(TCGA, "TCGA.*.HiSeqV2.gz"))):
    kohort = re.search(r"TCGA\.([A-Z]+)\.", os.path.basename(path)).group(1)
    df = pd.read_csv(path, sep="\t", index_col=0, low_memory=False)
    df.index = df.index.astype(str)
    if any(g not in df.index for g in SAAT12):
        continue
    kod = pd.Series([c[13:15] for c in df.columns], index=df.columns)
    tum = list(kod[kod.isin(["01", "02", "03"])].index)
    nrm = list(kod[kod == "11"].index)
    if len(nrm) < MIN_NORMAL:
        continue

    # yeterince ifade edilen genler
    ifade = df.loc[:, tum + nrm].mean(axis=1)
    mevcut = [g for g in panel_genler if g in df.index and ifade.get(g, 0) > 1]
    aday_arka = df.index[(ifade > 1) & (~df.index.isin(SAAT12))
                         & (~df.index.isin(panel_genler))]
    arka = list(RNG.choice(aday_arka, min(N_ARKAPLAN, len(aday_arka)),
                           replace=False))

    Xs_t = df.loc[SAAT12, tum].to_numpy(float)
    Xs_n = df.loc[SAAT12, nrm].to_numpy(float)
    hedefler = mevcut + arka
    Xg_t = df.loc[hedefler, tum].to_numpy(float)
    Xg_n = df.loc[hedefler, nrm].to_numpy(float)

    b_t = dengeli_baglanti(Xg_t, Xs_t, len(nrm), N_ALT)
    b_n = baglanti(rank(Xg_n), rank(Xs_n))
    d = b_t - b_n

    np_ = len(mevcut)
    d_panel, d_arka = d[:np_], d[np_:]
    bt_p, bn_p = b_t[:np_], b_n[:np_]
    # Sabit ifadeli genler NaN korelasyon uretebilir; bunlari disla
    ok_p = np.isfinite(d_panel) & np.isfinite(bt_p) & np.isfinite(bn_p)
    d_panel, bt_p, bn_p = d_panel[ok_p], bt_p[ok_p], bn_p[ok_p]
    mevcut = [g for g, k in zip(mevcut, ok_p) if k]
    np_ = len(mevcut)
    d_arka = d_arka[np.isfinite(d_arka)]

    # Panel genlerinde baglanti dustu mu? (eslestirilmis, gen bazinda)
    w = stats.wilcoxon(bt_p, bn_p, alternative="less")
    # Panelin dususu arka plandan farkli mi?
    mw = stats.mannwhitneyu(d_panel, d_arka, alternative="less")

    kohort_satir.append(dict(
        kohort=kohort, kanser_tr=KANSER_TR.get(kohort, kohort),
        n_tumor=len(tum), n_normal=len(nrm), n_panel_geni=np_,
        baglanti_normal=float(np.mean(bn_p)),
        baglanti_tumor=float(np.mean(bt_p)),
        d_baglanti_panel=float(np.mean(d_panel)),
        d_baglanti_arkaplan=float(np.mean(d_arka)),
        dusus_yuzde=100 * float(np.mean(d_panel)) / float(np.mean(bn_p)),
        p_panel_dusus=w.pvalue, p_panel_vs_arkaplan=mw.pvalue))

    for g, a, b, c in zip(mevcut, bn_p, bt_p, d_panel):
        gen_satir.append(dict(kohort=kohort, gen=g, baglanti_normal=a,
                              baglanti_tumor=b, d_baglanti=c))

    print("  %-5s (%-16s) n_t=%4d n_n=%3d | baglanti normal=%.3f tumor=%.3f "
          "-> %+.1f%% | arka plan %+.3f | p=%.1e (panel vs arka plan p=%.1e)"
          % (kohort, KANSER_TR.get(kohort, kohort), len(tum), len(nrm),
             np.mean(bn_p), np.mean(bt_p),
             100 * np.mean(d_panel) / np.mean(bn_p),
             np.mean(d_arka), w.pvalue, mw.pvalue))

koh = pd.DataFrame(kohort_satir).sort_values("d_baglanti_panel")
gen = pd.DataFrame(gen_satir)
koh.to_csv(os.path.join(RES, "E_baglanti_kohort.tsv"), sep="\t", index=False,
           float_format="%.4g")
gen.to_csv(os.path.join(RES, "E_baglanti_gen.tsv"), sep="\t", index=False,
           float_format="%.4g")

print("\n" + "=" * 74)
print("OZET")
print("=" * 74)
print(koh[["kohort", "kanser_tr", "baglanti_normal", "baglanti_tumor",
           "d_baglanti_panel", "d_baglanti_arkaplan", "dusus_yuzde",
           "p_panel_dusus"]].to_string(index=False,
                                       float_format=lambda x: "%.3g" % x))
print()
n_dus = (koh["d_baglanti_panel"] < 0).sum()
print("-> %d/%d kohortta ilac genlerinin saat baglantisi tumorde ZAYIFLADI"
      % (n_dus, len(koh)))
print("-> %d/%d kohortta bu dusus anlamli (p<0.05)"
      % ((koh["p_panel_dusus"] < 0.05).sum(), len(koh)))
print("-> ortalama dusus: %.1f%%" % koh["dusus_yuzde"].mean())
w2 = stats.wilcoxon(koh["baglanti_tumor"], koh["baglanti_normal"],
                    alternative="less")
print("-> kohortlar arasi eslestirilmis Wilcoxon: p = %.2g" % w2.pvalue)

# Gen bazinda, kohortlar arasinda en tutarli kopan baglantilar
print("\nKohortlar arasinda saat baglantisi en tutarli sekilde kopan")
print("ilac genleri (en az 8 kohortta olculmus):")
gg = (gen.groupby("gen")
      .agg(n_kohort=("d_baglanti", "size"),
           ort_d=("d_baglanti", "mean"),
           ort_normal=("baglanti_normal", "mean"),
           kohort_dusus=("d_baglanti", lambda s: int((s < 0).sum())))
      .query("n_kohort >= 8")
      .sort_values("ort_d"))
rol = panel.drop_duplicates("gen_insan").set_index("gen_insan")
gg["rol"] = rol["rol"].reindex(gg.index)
gg["ilaclar"] = (panel.groupby("gen_insan")["ilac"]
                 .apply(lambda s: ", ".join(sorted(set(s)))).reindex(gg.index))
gg.to_csv(os.path.join(RES, "E_baglanti_gen_ozet.tsv"), sep="\t",
          float_format="%.4g")
print(gg.head(15).to_string(float_format=lambda x: "%.3g" % x))

print("\n[kaydedildi] results/E_baglanti_kohort.tsv, E_baglanti_gen.tsv, "
      "E_baglanti_gen_ozet.tsv")
