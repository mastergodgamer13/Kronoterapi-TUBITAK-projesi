#!/usr/bin/env python3
"""
04 - Tumorde sirkadiyen saatin bozulmasi: CCD ve delta-CCD

Yontem (Shilts, Chen & Hughey 2018, PeerJ 6:e4327 uyarlamasi)
------------------------------------------------------------
Tek bir hastadan tek zaman noktasi orneklenmis veride ritim olculemez; ancak
saat genlerinin BIRBIRIYLE ES-IFADE (co-expression) oruntusu, saatin duzenli
isleyip islemedigini gosterir. Saglikli dokuda Arntl yuksekken Dbp dusuktur
(negatif korelasyon). Saat bozulursa bu orunti dagilir.

  1. Referans matris: 12 cekirdek saat geninin ikili Spearman korelasyonlari,
     farenin 12 organindan Fisher-z ortalamasiyla (agirlik n-3) birlestirilir.
     Egitim verisi (fare) ile test verisi (insan) kesin olarak ayrilir.
  2. CCD  = referans matrisin alt ucgen vektoru ile orneklem matrisinin alt
     ucgen vektoru arasindaki Oklid uzakligi (12 gen -> 66 deger).
     Kucuk CCD = saat orüntüsü korunmus.
  3. dCCD = CCD(tumor) - CCD(normal). Pozitif deger, tumorde saatin daha
     bozuk oldugunu gosterir.
  4. Anlamlilik: tumor/normal etiketleri 1000 kez karistirilarak (permutasyon)
     tek yonlu p degeri; Phipson-Smyth duzeltmesi (b+1)/(m+1).

Girdi : data/raw/tcga/TCGA.*.HiSeqV2.gz  (UCSC Xena, log2(norm_count+1))
        results/mouse_expr_log2.tsv
Cikti : results/D_ccd.tsv, results/D_referans_matris.tsv
"""
import glob
import os
import re

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
TCGA = os.path.join(ROOT, "data", "raw", "tcga")

SAAT12_FARE = ["Arntl", "Clock", "Npas2", "Cry1", "Cry2", "Per1", "Per2",
               "Per3", "Nr1d1", "Nr1d2", "Dbp", "Tef"]
SAAT12_INSAN = ["ARNTL", "CLOCK", "NPAS2", "CRY1", "CRY2", "PER1", "PER2",
                "PER3", "NR1D1", "NR1D2", "DBP", "TEF"]

MIN_NORMAL = 30          # Shilts ve ark. olcutu
N_PERM = 1000
RNG = np.random.default_rng(20261211)

KANSER_TR = {
    "BRCA": "meme karsinomu", "LUAD": "akciger adenokarsinomu",
    "LUSC": "akciger skuamoz hucreli karsinomu",
    "LIHC": "hepatoselluler karsinom", "KIRC": "berrak hucreli bobrek karsinomu",
    "KIRP": "papiller bobrek karsinomu", "THCA": "tiroid karsinomu",
    "PRAD": "prostat adenokarsinomu", "COAD": "kolon adenokarsinomu",
    "STAD": "mide adenokarsinomu", "HNSC": "bas-boyun skuamoz karsinomu",
    "UCEC": "endometriyum karsinomu", "BLCA": "mesane karsinomu",
    "KICH": "kromofob bobrek karsinomu", "ESCA": "ozofagus karsinomu",
    "CHOL": "kolanjiyokarsinom",
}
# Her kanser icin karsilik gelen normal doku (zamanlama analizine baglamak icin)
ESDEGER_DOKU = {
    "LIHC": "Liver", "CHOL": "Liver", "KIRC": "Kidney", "KIRP": "Kidney",
    "KICH": "Kidney", "LUAD": "Lung", "LUSC": "Lung",
}


def alt_ucgen(M):
    """Korelasyon matrisinin kesin alt ucgen vektoru (12 gen -> 66 deger)."""
    idx = np.tril_indices(M.shape[0], k=-1)
    return M[idx]


def spearman_matris(X):
    """X: (gen x ornek) -> (gen x gen) Spearman korelasyon matrisi."""
    r = stats.spearmanr(X, axis=1).statistic
    r = np.atleast_2d(np.asarray(r, dtype=float))
    np.fill_diagonal(r, 1.0)
    return r


def ccd(M, ref_vec):
    """Clock correlation distance: alt ucgen vektorler arasi Oklid uzakligi."""
    v = alt_ucgen(M)
    ok = np.isfinite(v) & np.isfinite(ref_vec)
    if ok.sum() < 10:
        return np.nan
    # Eksik deger varsa olcegi korumak icin normalize et
    return float(np.sqrt(np.sum((v[ok] - ref_vec[ok]) ** 2) * ok.size / ok.sum()))


# ------------------------------------------------- 1) referans matris (fare)
print("[1/3] Fare 12 organindan referans es-ifade matrisi olusturuluyor...")
expr = pd.read_csv(os.path.join(RES, "mouse_expr_log2.tsv"), sep="\t",
                   index_col=0)
meta = pd.read_csv(os.path.join(RES, "mouse_samples.tsv"), sep="\t").set_index("title")
eksik = [g for g in SAAT12_FARE if g not in expr.index]
if eksik:
    raise SystemExit("HATA: fare atlasinda bulunamayan saat geni: %s" % eksik)

z_top = np.zeros((12, 12))
w_top = 0.0
per_doku = {}
for doku, sub in meta.groupby("doku"):
    cols = [c for c in expr.columns if c in sub.index]
    X = expr.loc[SAAT12_FARE, cols].to_numpy(dtype=float)
    R = spearman_matris(X)
    per_doku[doku] = R
    n = len(cols)
    z = np.arctanh(np.clip(R, -0.999999, 0.999999))
    z_top += (n - 3) * z
    w_top += (n - 3)
REF = np.tanh(z_top / w_top)
np.fill_diagonal(REF, 1.0)
REF_VEC = alt_ucgen(REF)

ref_df = pd.DataFrame(REF, index=SAAT12_FARE, columns=SAAT12_FARE)
ref_df.to_csv(os.path.join(RES, "D_referans_matris.tsv"), sep="\t",
              float_format="%.4f")
print("    12 doku birlestirildi (toplam agirlik n-3 = %.0f)" % w_top)
print("    beklenen isaretler -> Arntl~Dbp: %+.2f (negatif olmali), "
      "Per1~Per2: %+.2f (pozitif olmali), Arntl~Npas2: %+.2f (pozitif olmali)"
      % (ref_df.loc["Arntl", "Dbp"], ref_df.loc["Per1", "Per2"],
         ref_df.loc["Arntl", "Npas2"]))

# Referans matrisin dokular arasi tutarliligi
vecs = np.array([alt_ucgen(per_doku[d]) for d in sorted(per_doku)])
ic = []
for i in range(len(vecs)):
    for j in range(i + 1, len(vecs)):
        ic.append(stats.spearmanr(vecs[i], vecs[j]).statistic)
print("    dokular arasi orunti tutarliligi (ikili Spearman) ortanca: %.2f"
      % np.median(ic))

# ------------------------------------------------- 2) TCGA kohortlari
print("\n[2/3] TCGA kohortlari isleniyor...")
sonuc = []
for path in sorted(glob.glob(os.path.join(TCGA, "TCGA.*.HiSeqV2.gz"))):
    kohort = re.search(r"TCGA\.([A-Z]+)\.", os.path.basename(path)).group(1)
    df = pd.read_csv(path, sep="\t", index_col=0, low_memory=False)
    df.index = df.index.astype(str)
    yok = [g for g in SAAT12_INSAN if g not in df.index]
    if yok:
        print("  %-5s ATLANDI (eksik saat geni: %s)" % (kohort, yok))
        continue

    kod = pd.Series([c[13:15] for c in df.columns], index=df.columns)
    tum_cols = list(kod[kod.isin(["01", "02", "03"])].index)
    nrm_cols = list(kod[kod == "11"].index)
    if len(nrm_cols) < MIN_NORMAL:
        print("  %-5s ATLANDI (normal n=%d < %d)" % (kohort, len(nrm_cols), MIN_NORMAL))
        continue

    S = df.loc[SAAT12_INSAN]
    Xt = S[tum_cols].to_numpy(dtype=float)
    Xn = S[nrm_cols].to_numpy(dtype=float)
    ccd_t = ccd(spearman_matris(Xt), REF_VEC)
    ccd_n = ccd(spearman_matris(Xn), REF_VEC)
    dccd = ccd_t - ccd_n

    # --- permutasyon: tumor/normal etiketlerini karistir
    birlesik = np.hstack([Xt, Xn])
    nt = Xt.shape[1]
    perm = np.empty(N_PERM)
    for k in range(N_PERM):
        p = RNG.permutation(birlesik.shape[1])
        perm[k] = (ccd(spearman_matris(birlesik[:, p[:nt]]), REF_VEC)
                   - ccd(spearman_matris(birlesik[:, p[nt:]]), REF_VEC))
    p_dccd = (np.sum(perm >= dccd) + 1) / (N_PERM + 1)

    # --- CCD'nin kendisi anlamli mi? 1000 rastgele 12-gen seti
    adaylar = df.index[(df.loc[:, tum_cols + nrm_cols].mean(axis=1) > 1)
                       & (~df.index.isin(SAAT12_INSAN))]
    rnd_t = np.empty(200)
    rnd_n = np.empty(200)
    for k in range(200):
        g = RNG.choice(adaylar, 12, replace=False)
        rnd_t[k] = ccd(spearman_matris(df.loc[g, tum_cols].to_numpy(float)), REF_VEC)
        rnd_n[k] = ccd(spearman_matris(df.loc[g, nrm_cols].to_numpy(float)), REF_VEC)
    p_ccd_t = (np.sum(rnd_t <= ccd_t) + 1) / 201
    p_ccd_n = (np.sum(rnd_n <= ccd_n) + 1) / 201

    sonuc.append(dict(
        kohort=kohort, kanser_tr=KANSER_TR.get(kohort, kohort),
        esdeger_normal_doku=ESDEGER_DOKU.get(kohort, ""),
        n_tumor=len(tum_cols), n_normal=len(nrm_cols),
        CCD_tumor=ccd_t, CCD_normal=ccd_n, dCCD=dccd,
        p_dCCD=p_dccd, p_CCD_tumor=p_ccd_t, p_CCD_normal=p_ccd_n,
        rastgele_CCD_ortanca=float(np.median(np.hstack([rnd_t, rnd_n])))))
    print("  %-5s tumor n=%4d normal n=%3d | CCD_t=%.2f CCD_n=%.2f "
          "dCCD=%+.3f (p=%.3f)"
          % (kohort, len(tum_cols), len(nrm_cols), ccd_t, ccd_n, dccd, p_dccd))

res = pd.DataFrame(sonuc).sort_values("dCCD", ascending=False)


def bh(p):
    p = np.asarray(p, float); n = p.size; o = np.argsort(p)
    adj = p[o] * n / np.arange(1, n + 1)
    adj = np.minimum.accumulate(adj[::-1])[::-1]
    out = np.empty(n); out[o] = np.clip(adj, 0, 1); return out


res["q_dCCD"] = bh(res["p_dCCD"].to_numpy())
res.to_csv(os.path.join(RES, "D_ccd.tsv"), sep="\t", index=False,
           float_format="%.4g")

print("\n[3/3] OZET")
print(res[["kohort", "kanser_tr", "n_tumor", "n_normal", "CCD_normal",
           "CCD_tumor", "dCCD", "p_dCCD", "q_dCCD"]]
      .to_string(index=False, float_format=lambda x: "%.3g" % x))

poz = (res["dCCD"] > 0).sum()
print("\n-> %d/%d kanser turunde dCCD > 0 (tumorde saat daha bozuk)"
      % (poz, len(res)))
print("-> %d/%d kanser turunde p < 0.05" % ((res["p_dCCD"] < 0.05).sum(), len(res)))
t = stats.wilcoxon(res["CCD_tumor"], res["CCD_normal"], alternative="greater")
print("-> eslestirilmis Wilcoxon (CCD_tumor > CCD_normal): p = %.2g" % t.pvalue)
tt = stats.ttest_rel(res["CCD_tumor"], res["CCD_normal"], alternative="greater")
print("-> eslestirilmis t testi: p = %.2g" % tt.pvalue)
print("\n[kaydedildi] results/D_ccd.tsv, results/D_referans_matris.tsv")
