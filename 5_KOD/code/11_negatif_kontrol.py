#!/usr/bin/env python3
"""
11 - V(t) ICIN NEGATIF KONTROL

H4'u guclu kilan sey, ilac genlerini RASTGELE genlerle karsilastirmakti.
Ayni mantik V(t) hassasiyet skoruna da uygulanir:

  Soru: V(t) gercekten bir sey mi olcuyor, yoksa ritmik genlerden olusan
        HERHANGI bir kume benzer genlikte bir egri mi uretir?

  Yontem: Her gercek ilac icin, ayni dokuda, ayni SAYIDA ve ayni ROL
          dagilimina sahip rastgele gen kumeleri olusturulur (N_SAHTE
          kez). Her sahte "ilac" icin V(t) hesaplanip genligine bakilir.
          Gercek ilacin genligi, sahte dagilimin neresinde?

  Not: Rastgele genler, gercek panel genleriyle AYNI ritmiklik olcutunu
       (q < 0,05) saglayanlar arasindan secilir. Aksi halde karsilastirma
       haksiz olurdu: ritmik olmayan genlerden olusan bir kume zaten
       dusuk genlik verirdi ve gercek ilac otomatik olarak "kazanirdi".

Cikti: results/I_negatif_kontrol.tsv, results/11_rapor.txt
"""
import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
DATA = os.path.join(ROOT, "data")

N_SAHTE = 1000
V_Q_ESIK = 0.05
MIN_GEN = 3
GRID = np.arange(0, 24, 0.25)
RNG = np.random.default_rng(20261212)

ARTIRAN = {"hedef", "aktivasyon", "alim", "kofaktor"}

rapor = []


def yaz(s=""):
    print(s)
    rapor.append(s)


def vt_genlik(genlik, akrofaz, agirlik):
    """Verilen gen kumesi icin V(t) egrisinin tepe-dip genligini dondurur."""
    V = np.zeros_like(GRID)
    for A, phi, w in zip(genlik, akrofaz, agirlik):
        V += w * A * np.cos(2 * np.pi * (GRID - phi) / 24)
    V /= len(genlik)
    return V.max() - V.min(), V


def main():
    cos = pd.read_csv(os.path.join(RES, "cosinor_all.tsv.gz"), sep="\t")
    panel = pd.read_csv(os.path.join(DATA, "gene_panel.csv"))
    win = pd.read_csv(os.path.join(RES, "C_zamanlama_penceresi.tsv"), sep="\t")

    yaz("=" * 74)
    yaz("V(t) NEGATIF KONTROLU")
    yaz("=" * 74)
    yaz("Her gercek ilac-doku cifti icin, ayni dokuda ayni sayida ve ayni")
    yaz("rol dagilimina sahip %d rastgele gen kumesi uretilir." % N_SAHTE)
    yaz("Rastgele genler de q < %.2f olcutunu saglayanlar arasindan secilir."
        % V_Q_ESIK)
    yaz()
    yaz("%-16s%-12s%6s%11s%13s%9s%8s"
        % ("ilac", "doku", "n", "gercek_A", "sahte_ort", "z", "p"))
    yaz("-" * 76)

    satir = []
    for r in win.itertuples():
        doku = r.doku
        dk = cos[(cos.doku == doku) & (cos.q_FDR < V_Q_ESIK)]
        if len(dk) < 50:
            continue
        havuz = dk.set_index("gen_fare")

        # gercek ilacin genleri ve rolleri
        pg = panel[panel.ilac == r.ilac]
        kullan = [(g, rol) for g, rol in zip(pg.gen_fare, pg.rol)
                  if g in havuz.index]
        if len(kullan) < MIN_GEN:
            continue
        n = len(kullan)
        n_arti = sum(1 for _, rol in kullan if rol in ARTIRAN)

        A_g = np.array([havuz.loc[g, "genlik_log2"] for g, _ in kullan])
        P_g = np.array([havuz.loc[g, "akrofaz_CT"] for g, _ in kullan])
        W_g = np.array([1.0 if rol in ARTIRAN else -1.0 for _, rol in kullan])
        gercek_A, _ = vt_genlik(A_g, P_g, W_g)

        # sahte kumeler: ayni n, ayni +/- dagilimi
        adaylar = havuz.index.unique().to_numpy()
        A_h = havuz["genlik_log2"].to_numpy()
        P_h = havuz["akrofaz_CT"].to_numpy()
        idx_hepsi = np.arange(len(havuz))
        sahte = np.empty(N_SAHTE)
        W_sahte = np.array([1.0] * n_arti + [-1.0] * (n - n_arti))
        for i in range(N_SAHTE):
            sec = RNG.choice(idx_hepsi, size=n, replace=False)
            sahte[i], _ = vt_genlik(A_h[sec], P_h[sec], W_sahte)

        ort, sd = sahte.mean(), sahte.std()
        z = (gercek_A - ort) / sd if sd > 0 else np.nan
        p = (int((sahte >= gercek_A).sum()) + 1) / (N_SAHTE + 1)

        yaz("%-16s%-12s%6d%11.4f%13.4f%9.2f%8.3f"
            % (r.ilac, r.doku_tr if hasattr(r, "doku_tr") else doku,
               n, gercek_A, ort, z, p))
        satir.append(dict(ilac=r.ilac, doku=doku, n_gen=n,
                          gercek_genlik=gercek_A, sahte_ortalama=ort,
                          sahte_sd=sd, z=z, p=p))

    s = pd.DataFrame(satir)
    if len(s) == 0:
        yaz("Yeterli veri yok.")
        return

    from statsmodels.stats.multitest import multipletests
    s["q"] = multipletests(s["p"], method="fdr_bh")[1]
    anlamli = int((s.q < 0.05).sum())

    yaz()
    yaz("=" * 74)
    yaz("SONUC")
    yaz("=" * 74)
    yaz("Test edilen ilac-doku cifti : %d" % len(s))
    yaz("Rastgeleden anlamli yuksek  : %d (q < 0,05)" % anlamli)
    yaz("Ortalama z skoru            : %+.2f" % s.z.mean())
    yaz()
    if anlamli == 0:
        yaz("-> HICBIR ilac, ayni buyuklukteki rastgele ritmik gen")
        yaz("   kumelerinden anlamli olarak ayrilmiyor.")
        yaz()
        yaz("   Bu, V(t)'nin ilaca OZGU bir sinyal tasimadigini gosterir:")
        yaz("   ritmik genlerden olusan herhangi bir kume benzer genlikte")
        yaz("   bir egri uretmektedir. Dolayisiyla V(t) ile uretilen saat")
        yaz("   ongoruleri, ilacin farmakolojisinden degil, dokudaki genel")
        yaz("   ritim yapisindan kaynaklaniyor olabilir.")
        yaz()
        yaz("   Bu bulgu H2'nin zaten zayif olan destegini daha da zayiflatir")
        yaz("   ve raporda ACIKCA belirtilmelidir.")
    else:
        yaz("-> %d ilac rastgeleden anlamli olarak ayriliyor. Bu ilaclarda" % anlamli)
        yaz("   V(t), ilaca ozgu bir sinyal tasimaktadir. Geri kalanlarda")
        yaz("   ise ongoruler dokunun genel ritim yapisini yansitiyor")
        yaz("   olabilir; bu ayrim raporda belirtilmelidir.")

    s.sort_values("q").to_csv(os.path.join(RES, "I_negatif_kontrol.tsv"),
                              sep="\t", index=False, float_format="%.4g")
    with open(os.path.join(RES, "11_rapor.txt"), "w") as fh:
        fh.write("\n".join(rapor) + "\n")
    print("\n[kaydedildi] results/I_negatif_kontrol.tsv, results/11_rapor.txt")


if __name__ == "__main__":
    main()
