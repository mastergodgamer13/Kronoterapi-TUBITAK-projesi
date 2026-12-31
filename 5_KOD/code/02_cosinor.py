#!/usr/bin/env python3
"""
02 - Kosinor (cosinor) regresyonu ile 24 saatlik ritim analizi

Model:  y(t) = M + A * cos( 2*pi*(t - phi) / 24 )
Dogrusallastirilmis hali:  y = M + b1*cos(w t) + b2*sin(w t),  w = 2*pi/24
        A   = sqrt(b1^2 + b2^2)                 (log2 olcekte genlik)
        phi = atan2(b2, b1) * 24 / (2*pi)  mod 24   (akrofaz = tepe saati, CT)

Anlamlilik: tam model ile yalnizca sabit terim iceren modelin F testi
            (df1 = 2, df2 = n - 3), ardindan Benjamini-Hochberg FDR.

Girdi : results/mouse_expr_log2.tsv, results/mouse_samples.tsv
Cikti : results/cosinor_all.tsv.gz   (tum genler x 12 doku)
        results/cosinor_panel.tsv    (ilac paneli + saat genleri)
        results/cosinor_ozet.tsv     (doku basina ritmik gen sayilari)
"""
import os

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
DATA = os.path.join(ROOT, "data")

PERIOD = 24.0
FDR_ESIK = 0.05
# Ritmik kabul olcutu: FDR < 0.05 VE tepe/dip kat farki >= 1.2
# (mikroarray genlikleri sikistirdigi icin literaturde yaygin kullanilan esik)
KAT_ESIK = 1.2
GENLIK_ESIK = np.log2(KAT_ESIK) / 2   # ~0.132 log2


def bh_fdr(p):
    """Benjamini-Hochberg duzeltilmis q degerleri."""
    p = np.asarray(p, dtype=float)
    ok = np.isfinite(p)
    q = np.full(p.shape, np.nan)
    pv = p[ok]
    n = pv.size
    if n == 0:
        return q
    order = np.argsort(pv)
    ranked = pv[order]
    adj = ranked * n / np.arange(1, n + 1)
    adj = np.minimum.accumulate(adj[::-1])[::-1]
    out = np.empty(n)
    out[order] = np.clip(adj, 0, 1)
    q[ok] = out
    return q


def cosinor(Y, t, period=PERIOD):
    """
    Y : (gen x ornek) ifade matrisi (numpy)
    t : (ornek,) zaman vektoru (saat)
    Tum genler icin ayni tasarim matrisi oldugundan tek seferde cozuyoruz.
    """
    n = len(t)
    w = 2 * np.pi / period
    X = np.column_stack([np.ones(n), np.cos(w * t), np.sin(w * t)])
    # En kucuk kareler: beta = (X'X)^-1 X'Y'
    XtX_inv = np.linalg.pinv(X.T @ X)
    beta = (XtX_inv @ X.T @ Y.T).T          # (gen x 3)
    fit = beta @ X.T                         # (gen x ornek)
    resid = Y - fit
    sse = np.einsum("ij,ij->i", resid, resid)
    ybar = Y.mean(axis=1, keepdims=True)
    sst = np.einsum("ij,ij->i", Y - ybar, Y - ybar)
    ssr = sst - sse

    df1, df2 = 2, n - 3
    with np.errstate(divide="ignore", invalid="ignore"):
        F = (ssr / df1) / (sse / df2)
        r2 = ssr / sst
    F = np.where(np.isfinite(F) & (F > 0), F, 0.0)
    p = stats.f.sf(F, df1, df2)

    mesor = beta[:, 0]
    b1, b2 = beta[:, 1], beta[:, 2]
    amp = np.sqrt(b1 ** 2 + b2 ** 2)
    phase = (np.arctan2(b2, b1) * period / (2 * np.pi)) % period
    return dict(mesor=mesor, amp=amp, akrofaz=phase, r2=r2, F=F, p=p)


def main():
    expr = pd.read_csv(os.path.join(RES, "mouse_expr_log2.tsv"), sep="\t",
                       index_col=0)
    meta = pd.read_csv(os.path.join(RES, "mouse_samples.tsv"), sep="\t")
    meta = meta.set_index("title").loc[list(expr.columns)]

    kayitlar = []
    print("Doku basina kosinor regresyonu:")
    for doku, sub in meta.groupby("doku", sort=True):
        cols = list(sub.index)
        t = sub["CT"].to_numpy(dtype=float)
        Y = expr[cols].to_numpy(dtype=float)
        # Ifade edilmeyen genleri cikar (log2 < 5 ~ gurultu tabani)
        ifade = Y.mean(axis=1) >= 5.0
        r = cosinor(Y[ifade], t)
        df = pd.DataFrame({
            "gen_fare": expr.index[ifade],
            "doku": doku,
            "doku_tr": sub["doku_tr"].iloc[0],
            "n": len(cols),
            "mesor": r["mesor"],
            "genlik_log2": r["amp"],
            "akrofaz_CT": r["akrofaz"],
            "r2": r["r2"],
            "p": r["p"],
        })
        df["q_FDR"] = bh_fdr(df["p"].to_numpy())
        df["tepe_dip_kat"] = 2 ** (2 * df["genlik_log2"])
        df["ritmik"] = (df["q_FDR"] < FDR_ESIK) & (df["genlik_log2"] >= GENLIK_ESIK)
        kayitlar.append(df)
        print("  %-13s  ifade edilen gen: %5d   ritmik (q<%.2f & >=%.1f kat): %5d  (%.1f%%)"
              % (doku, ifade.sum(), FDR_ESIK, KAT_ESIK,
                 df["ritmik"].sum(), 100 * df["ritmik"].mean()))

    allres = pd.concat(kayitlar, ignore_index=True)
    allres.to_csv(os.path.join(RES, "cosinor_all.tsv.gz"), sep="\t",
                  index=False, float_format="%.5g")

    ozet = (allres.groupby(["doku", "doku_tr"])
            .agg(ifade_gen=("gen_fare", "size"),
                 ritmik_gen=("ritmik", "sum"),
                 ritmik_yuzde=("ritmik", lambda s: 100 * s.mean()),
                 ortalama_genlik=("genlik_log2", "mean"))
            .reset_index().sort_values("ritmik_yuzde", ascending=False))
    ozet.to_csv(os.path.join(RES, "cosinor_ozet.tsv"), sep="\t", index=False,
                float_format="%.4g")

    # --- Panel genleri ---
    panel = pd.read_csv(os.path.join(DATA, "gene_panel.csv"))
    saat = pd.read_csv(os.path.join(DATA, "clock_genes.csv"))

    # Cok ortologlu kayitlari ac (Abcb1a;Abcb1b -> iki satir)
    panel = panel.assign(gen_fare=panel["gen_fare"].str.split(";")).explode("gen_fare")
    panel["gen_fare"] = panel["gen_fare"].str.strip()

    pan = panel.merge(allres, on="gen_fare", how="left")
    pan.to_csv(os.path.join(RES, "cosinor_panel.tsv"), sep="\t", index=False,
               float_format="%.5g")

    sg = saat.merge(allres, on="gen_fare", how="left")
    sg.to_csv(os.path.join(RES, "cosinor_saat.tsv"), sep="\t", index=False,
              float_format="%.5g")

    bulunmayan = sorted(set(panel["gen_fare"]) - set(allres["gen_fare"]))
    print("\nPanel: %d ilac-gen kaydi, %d tekil fare geni"
          % (len(panel), panel["gen_fare"].nunique()))
    if bulunmayan:
        print("  atlasta bulunmayan/ifade edilmeyen: %s" % ", ".join(bulunmayan))

    # Toksisite acisindan kritik dokularda ritmik panel geni sayisi
    print("\nIlac panelindeki genlerin ritmikligi (toksisite dokulari):")
    for doku in ["Liver", "Kidney", "Heart", "Lung", "Muscle"]:
        s = pan[pan["doku"] == doku]
        if len(s) == 0:
            continue
        u = s.drop_duplicates("gen_fare")
        print("  %-9s ritmik %2d / %2d panel geni (%.0f%%)   |  genom geneli %.0f%%"
              % (doku, int(u["ritmik"].sum()), len(u),
                 100 * u["ritmik"].mean(),
                 100 * allres.loc[allres["doku"] == doku, "ritmik"].mean()))

    print("\nSaat genleri (dogrulama, karaciger):")
    liv = sg[sg["doku"] == "Liver"].sort_values("akrofaz_CT")
    for _, r in liv.iterrows():
        if pd.notna(r["akrofaz_CT"]):
            print("  %-9s akrofaz CT%4.1f  genlik %.2f  q=%.1e"
                  % (r["gen_fare"], r["akrofaz_CT"] % 24, r["genlik_log2"], r["q_FDR"]))


if __name__ == "__main__":
    main()
