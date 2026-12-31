#!/usr/bin/env python3
"""
10 - SAGLAMLIK KONTROLLERI

H3 bulgusuna (11/11 kohortta dCCD > 0) yoneltilebilecek uc itirazi sinar:

  A) ORNEKLEM YANLILIGI
     TCGA'da tumor sayisi normalden 7-12 kat fazladir. Spearman korelasyonu
     kucuk orneklemde daha gurultuludur; gurultulu korelasyonlar referanstan
     daha cok sapar, yani NORMALIN CCD'sini yukseltir. Bu, dCCD'yi
     KUCULTUR - yani yanlilik bulgunun aleyhine calisir. Bunu gostermek
     icin tumorler normal sayisina indirilip dCCD yeniden hesaplanir.

  B) INFILTRASYON KARISTIRICISI
     Tumor ornekleri stroma ve bagisiklik hucresi karisimi icerir. Saat
     geni es-ifade oruntusu bu karisimdan bozulmus olabilir. Ifadeden
     bagisiklik ve stroma skoru hesaplanip dCCD ile iliskisine bakilir.

  C) GUC ANALIZI
     Tavan etkisi testi (pay ~ dCCD) p = 0,068 ile anlamsiz cikti.
     Mevcut etki buyuklugunde kac kohort gerekirdi?

Cikti: results/H_saglamlik.tsv, results/10_rapor.txt
"""
import os

import numpy as np
import pandas as pd
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
DATA = os.path.join(ROOT, "data")
HAM = os.path.join(DATA, "raw", "tcga")

N_ALT = 50                        # alt-orneklem tekrari
RNG = np.random.default_rng(20261212)

# ESTIMATE mantigiyla sadelestirilmis imza setleri.
# Bagisiklik: lokosit ve T/B hucre belirtecleri.
# Stroma: fibroblast ve hucre disi matriks belirtecleri.
IMMUN = ["PTPRC", "CD3D", "CD3E", "CD2", "CD8A", "CD19", "MS4A1",
         "CD79A", "LCK", "ZAP70", "ITGAL", "CCL5"]
STROMA = ["COL1A1", "COL1A2", "COL3A1", "FAP", "THY1", "ACTA2",
          "PDGFRB", "FN1", "SPARC", "VIM"]

rapor = []


def yaz(s=""):
    print(s)
    rapor.append(s)


def kor(X):
    return pd.DataFrame(X).T.corr(method="spearman").values


def ccd(M, M_ref, alt):
    return float(np.sqrt(np.nansum((M[alt] - M_ref[alt]) ** 2)))


def main():
    ref = pd.read_csv(os.path.join(RES, "D_referans_matris.tsv"),
                      sep="\t", index_col=0)
    sg = pd.read_csv(os.path.join(DATA, "clock_genes.csv"))
    f2i = dict(zip(sg.gen_fare, sg.gen_insan))
    fare_adlari = list(ref.columns)
    insan_adlari = [f2i[g] for g in fare_adlari]
    M_ref_tam = ref.values

    d = pd.read_csv(os.path.join(RES, "D_ccd.tsv"), sep="\t")

    yaz("=" * 74)
    yaz("A) ORNEKLEM YANLILIGI KONTROLU")
    yaz("=" * 74)
    yaz("Tumorler her kohortta normal sayisina indirilip (%d tekrar)" % N_ALT)
    yaz("dCCD yeniden hesaplanir. Beklenti: dCCD pozitif kalmali ve")
    yaz("alt-orneklenmis deger, tam orneklemdekinden BUYUK veya ona yakin")
    yaz("olmali (cunku yanlilik dCCD'yi kuculten yonde calisir).")
    yaz()
    yaz("%-7s%7s%8s%10s%12s%10s%9s"
        % ("kohort", "n_tum", "n_nor", "dCCD_tam", "dCCD_altorn", "sd", "p_boot"))
    yaz("-" * 74)

    satir = []
    for r in d.itertuples():
        yol = os.path.join(HAM, "TCGA.%s.HiSeqV2.gz" % r.kohort)
        if not os.path.exists(yol):
            yaz("%-7s  veri yok, atlandi" % r.kohort)
            continue
        X = pd.read_csv(yol, sep="\t", index_col=0)

        kullan = [h for h in insan_adlari if h in X.index]
        sec = [i for i, h in enumerate(insan_adlari) if h in X.index]
        M_ref = M_ref_tam[np.ix_(sec, sec)]
        n_g = len(kullan)
        alt = np.tril(np.ones((n_g, n_g), bool), -1)
        S = X.loc[kullan]

        tip = pd.Series([c[13:15] for c in S.columns], index=S.columns)
        T = S.loc[:, tip.isin(["01", "02", "03"])].values
        N = S.loc[:, tip == "11"].values
        n_nor = N.shape[1]

        ccd_n = ccd(kor(N), M_ref, alt)
        # Tumorleri normal sayisina indir, N_ALT kez
        dd = np.empty(N_ALT)
        for i in range(N_ALT):
            idx = RNG.choice(T.shape[1], size=n_nor, replace=False)
            dd[i] = ccd(kor(T[:, idx]), M_ref, alt) - ccd_n
        # Alt-orneklemlerin kacinda dCCD <= 0?
        p_boot = float((dd <= 0).mean())

        yaz("%-7s%7d%8d%10.3f%12.3f%10.3f%9.3f"
            % (r.kohort, T.shape[1], n_nor, r.dCCD, dd.mean(), dd.std(), p_boot))
        satir.append(dict(kohort=r.kohort, n_tumor=T.shape[1], n_normal=n_nor,
                          dCCD_tam=r.dCCD, dCCD_altornek=dd.mean(),
                          dCCD_altornek_sd=dd.std(), oran_negatif=p_boot,
                          CCD_normal=ccd_n))

    s = pd.DataFrame(satir)
    yaz()
    poz = int((s.dCCD_altornek > 0).sum())
    yaz("Alt-orneklemeden sonra dCCD > 0 olan kohort: %d / %d" % (poz, len(s)))
    w = stats.wilcoxon(s.dCCD_altornek)
    yaz("Tek ornek Wilcoxon (dCCD_altornek = 0 mi?): p = %.5f" % w.pvalue)
    fark = s.dCCD_altornek - s.dCCD_tam
    yaz("Alt-orneklem - tam orneklem farki: ortalama %+.3f (sd %.3f)"
        % (fark.mean(), fark.std()))
    if fark.mean() > 0:
        yaz()
        yaz("-> Alt-orneklenmis dCCD, tam orneklemdekinden BUYUK. Bu,")
        yaz("   beklentiyi dogrular: esitsiz orneklem buyuklugu dCCD'yi")
        yaz("   KUCULTEN yonde yanlilik yaratmaktadir. Dolayisiyla H3")
        yaz("   bulgusu bir orneklem yapay sonucu DEGILDIR; aksine")
        yaz("   bildirilen degerler muhafazakardir.")
    else:
        yaz()
        yaz("-> Alt-orneklenmis dCCD daha kucuk. Orneklem buyuklugu farki")
        yaz("   bulguyu bir miktar sismis gosteriyor olabilir; yine de")
        yaz("   isaret ve anlamlilik korunuyorsa sonuc ayakta kalir.")

    # ---------------------------------------------------------------
    yaz()
    yaz("=" * 74)
    yaz("B) INFILTRASYON KARISTIRICISI")
    yaz("=" * 74)
    yaz("Tumor ornekleri stroma ve bagisiklik hucresi icerir. Bu karisim")
    yaz("saat es-ifade oruntusunu bozuyor olabilir. Her kohortta tumor")
    yaz("orneklerinin ortalama bagisiklik ve stroma skoru hesaplanip")
    yaz("dCCD ile iliskisine bakilir.")
    yaz()
    inf = []
    for r in d.itertuples():
        yol = os.path.join(HAM, "TCGA.%s.HiSeqV2.gz" % r.kohort)
        if not os.path.exists(yol):
            continue
        X = pd.read_csv(yol, sep="\t", index_col=0)
        tip = pd.Series([c[13:15] for c in X.columns], index=X.columns)
        T = X.loc[:, tip.isin(["01", "02", "03"])]
        N = X.loc[:, tip == "11"]
        gi = [g for g in IMMUN if g in X.index]
        gs = [g for g in STROMA if g in X.index]
        # Tumor ile normal arasindaki infiltrasyon FARKI
        d_im = float(T.loc[gi].mean().mean() - N.loc[gi].mean().mean())
        d_st = float(T.loc[gs].mean().mean() - N.loc[gs].mean().mean())
        inf.append(dict(kohort=r.kohort, d_immun=d_im, d_stroma=d_st,
                        dCCD=r.dCCD))
    g = pd.DataFrame(inf)
    yaz("%-7s%12s%12s%10s" % ("kohort", "d_immun", "d_stroma", "dCCD"))
    yaz("-" * 42)
    for r in g.itertuples():
        yaz("%-7s%12.3f%12.3f%10.3f" % (r.kohort, r.d_immun, r.d_stroma, r.dCCD))
    yaz()
    for ad, sut in [("bagisiklik", "d_immun"), ("stroma", "d_stroma")]:
        pr = stats.pearsonr(g[sut], g.dCCD)
        sp = stats.spearmanr(g[sut], g.dCCD)
        yaz("%s farki ~ dCCD:  Pearson r = %+.3f (p = %.3f) | "
            "Spearman r = %+.3f (p = %.3f)"
            % (ad, pr[0], pr[1], sp[0], sp[1]))
    anlamli = any(stats.pearsonr(g[s_], g.dCCD)[1] < 0.05
                  for s_ in ["d_immun", "d_stroma"])
    yaz()
    if anlamli:
        yaz("-> Infiltrasyon farki dCCD ile ANLAMLI iliskili. Bu bir")
        yaz("   KARISTIRICIDIR ve raporda sinirlilik olarak belirtilmelidir:")
        yaz("   olculen bozulmanin bir kismi hucre karisimindan geliyor olabilir.")
    else:
        yaz("-> Infiltrasyon farki ile dCCD arasinda anlamli iliski YOK.")
        yaz("   Bu, olculen saat bozulmasinin basitce hucre karisimi")
        yaz("   degisiminden kaynaklanmadigini destekler. Kesin kanit")
        yaz("   degildir (n = %d kohort, guc dusuk) ama en bariz" % len(g))
        yaz("   alternatif aciklamayi zayiflatir.")

    # ---------------------------------------------------------------
    yaz()
    yaz("=" * 74)
    yaz("C) GUC ANALIZI - tavan etkisi testi icin kac kohort gerekir?")
    yaz("=" * 74)
    r_goz = stats.pearsonr(d.pay, d.dCCD)
    n_goz = len(d)
    yaz("Gozlenen: r = %+.3f, n = %d, p = %.4f" % (r_goz[0], n_goz, r_goz[1]))
    yaz()
    yaz("Fisher z donusumu ile, alfa = 0,05 (iki yonlu) ve hedef guc icin")
    yaz("gereken kohort sayisi:")
    yaz()
    z_r = np.arctanh(abs(r_goz[0]))
    yaz("%-10s%12s" % ("hedef guc", "gereken n"))
    yaz("-" * 22)
    for guc in [0.80, 0.90, 0.95]:
        z_a = stats.norm.ppf(1 - 0.05 / 2)
        z_b = stats.norm.ppf(guc)
        n_ger = int(np.ceil(((z_a + z_b) / z_r) ** 2 + 3))
        yaz("%-10s%12d" % ("%%%d" % int(guc * 100), n_ger))
    z_b_goz = z_r * np.sqrt(n_goz - 3) - stats.norm.ppf(1 - 0.05 / 2)
    guc_goz = stats.norm.cdf(z_b_goz)
    yaz()
    yaz("Mevcut calismanin gucu: %.0f%%" % (guc_goz * 100))
    yaz()
    yaz("-> %d kohortla bu testin gucu yalnizca %%%.0f'dir. Yani iliski"
        % (n_goz, guc_goz * 100))
    yaz("   gercekten var olsa bile, bu buyuklukte bir calismada onu")
    yaz("   saptama olasiligimiz dusuktur. p = %.3f'in anlamsiz cikmasi"
        % r_goz[1])
    yaz("   'iliski yok' demek DEGIL, 'bu veriyle karar veremiyoruz'")
    yaz("   demektir. Bu ayrim onemlidir.")

    s = s.merge(g[["kohort", "d_immun", "d_stroma"]], on="kohort", how="left")
    s.to_csv(os.path.join(RES, "H_saglamlik.tsv"), sep="\t", index=False,
             float_format="%.4g")
    with open(os.path.join(RES, "10_rapor.txt"), "w") as fh:
        fh.write("\n".join(rapor) + "\n")
    print("\n[kaydedildi] results/H_saglamlik.tsv, results/10_rapor.txt")


if __name__ == "__main__":
    main()
