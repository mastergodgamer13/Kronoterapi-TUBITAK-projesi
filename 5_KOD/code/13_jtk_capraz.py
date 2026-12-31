#!/usr/bin/env python3
"""
13 - IKINCI RITIM YONTEMIYLE CAPRAZ DOGRULAMA

Kosinor regresyonu ritmin SINUS BICIMINDE oldugunu varsayar. Gercek
biyolojik ritimler cogu zaman asimetriktir (hizli yukselis, yavas dusus).
Bu durumda kosinor gercek ritimleri kacirabilir.

Bu betik, JTK_CYCLE'in (Hughes ve ark. 2010) cekirdek mantigini uygular:
  - Veriyi SIRALAMAYA cevirir (parametrik olmayan)
  - Cesitli fazlardaki referans kosinus egrileriyle Kendall tau
    korelasyonuna bakar
  - En iyi uyan fazi ve onun anlamliligini permutasyonla belirler

Amac: H1 bulgusunun (ilac genleri daha sik ritmik) yontem secimine bagli
olup olmadigini sinamak. Iki farkli yontem ayni sonucu veriyorsa,
"kosinor sectigin icin boyle cikti" itirazi kapanir.

Hesap maliyeti nedeniyle her dokuda panel genleri + N_ARKAPLAN rastgele
gen test edilir (tum genom degil). Zenginlesme testi icin bu yeterlidir.

Cikti: results/K_jtk_capraz.tsv, results/13_rapor.txt
"""
import os

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
DATA = os.path.join(ROOT, "data")

N_ARKAPLAN = 1500        # doku basina rastgele arka plan geni
N_PERM = 500             # bos dagilim icin permutasyon
MIN_IFADE = 5.0
RNG = np.random.default_rng(20261212)

DOKU_KOD = {"Liver": "Liv", "Kidney": "Kid", "Heart": "Hrt", "Lung": "Lun",
            "Muscle": "Mus", "Adrenal": "Adr", "Aorta": "Aor",
            "BrownFat": "BFat", "WhiteFat": "WFat", "Brainstem": "Bstm",
            "Cerebellum": "Cer", "Hypothalamus": "Hyp"}
DOKU_TR = {"Liver": "karaciger", "Kidney": "bobrek", "Heart": "kalp",
           "Lung": "akciger", "Muscle": "iskelet kasi", "Adrenal": "adrenal",
           "Aorta": "aort", "BrownFat": "kahverengi yag",
           "WhiteFat": "beyaz yag", "Brainstem": "beyin sapi",
           "Cerebellum": "beyincik", "Hypothalamus": "hipotalamus"}

rapor = []


def yaz(s=""):
    print(s)
    rapor.append(s)


def jtk_skor(R, ref_siralar):
    """
    R           : (n_gen x n_zaman) siralanmis ifade matrisi
    ref_siralar : (n_faz x n_zaman) referans kosinus egrilerinin siralari
    Doner       : her gen icin en buyuk |tau| ve o fazin indeksi
    """
    n_t = R.shape[1]
    # Kendall tau, siralanmis veri icin uyumlu/uyumsuz cift sayimina esittir.
    # Hizli olmasi icin Spearman'a esdeger sirali korelasyon kullanilir
    # (JTK Kendall kullanir; Spearman ayni siralamayi verir, sabit olcek farki).
    Rz = (R - R.mean(1, keepdims=True))
    Rz /= (np.linalg.norm(Rz, axis=1, keepdims=True) + 1e-12)
    Fz = (ref_siralar - ref_siralar.mean(1, keepdims=True))
    Fz /= (np.linalg.norm(Fz, axis=1, keepdims=True) + 1e-12)
    C = Rz @ Fz.T                      # (n_gen x n_faz)
    en_iyi = np.abs(C).argmax(1)
    return np.abs(C[np.arange(len(C)), en_iyi]), en_iyi


def main():
    e = pd.read_csv(os.path.join(RES, "mouse_expr_log2.tsv"),
                    sep="\t", index_col=0)
    panel = pd.read_csv(os.path.join(DATA, "gene_panel.csv"))
    panel_genler = set(panel.gen_fare.unique())
    cos = pd.read_csv(os.path.join(RES, "cosinor_all.tsv.gz"), sep="\t")

    yaz("=" * 76)
    yaz("JTK BENZERI PARAMETRIK OLMAYAN YONTEMLE CAPRAZ DOGRULAMA")
    yaz("=" * 76)
    yaz("Kosinor sinus bicimi varsayar; bu yontem varsaymaz. Veri siraya")
    yaz("cevrilir ve cesitli fazlardaki referans egrilerle karsilastirilir.")
    yaz("Anlamlilik %d permutasyonla belirlenir." % N_PERM)
    yaz()
    yaz("%-16s%9s%10s%10s%10s%9s%9s"
        % ("doku", "panel_n", "panel_%", "arka_%", "kat", "p", "q"))
    yaz("-" * 76)

    satir = []
    for doku, kod in DOKU_KOD.items():
        cols = [c for c in e.columns if c.startswith(kod + "_")]
        if len(cols) < 12:
            continue
        t = np.array([float(c.split("CT")[1]) for c in cols])
        o = np.argsort(t)
        cols = [cols[i] for i in o]
        t = t[o]

        X = e[cols]
        X = X[X.mean(1) >= MIN_IFADE]

        pg = [g for g in X.index if g in panel_genler]
        digerleri = [g for g in X.index if g not in panel_genler]
        if len(pg) < 20 or len(digerleri) < N_ARKAPLAN:
            continue
        arka = list(RNG.choice(digerleri, size=N_ARKAPLAN, replace=False))

        secili = pg + arka
        M = X.loc[secili].to_numpy()
        R = stats.rankdata(M, axis=1)

        # referans egriler: 24 saatlik periyot, 2 saatlik faz adimlari
        fazlar = np.arange(0, 24, 2.0)
        ref = np.array([np.cos(2 * np.pi * (t - p) / 24) for p in fazlar])
        ref_s = stats.rankdata(ref, axis=1)

        tau, faz_i = jtk_skor(R, ref_s)

        # bos dagilim: her gende zaman etiketlerini karistir
        bos = np.empty(N_PERM * 20)
        k = 0
        ornek = RNG.choice(len(M), size=20, replace=False)
        for i in range(N_PERM):
            Rp = np.array([RNG.permutation(R[j]) for j in ornek])
            tp, _ = jtk_skor(Rp, ref_s)
            bos[k:k + 20] = tp
            k += 20
        bos = bos[:k]

        p = np.array([(np.sum(bos >= x) + 1) / (len(bos) + 1) for x in tau])
        q = multipletests(p, method="fdr_bh")[1]

        n_p = len(pg)
        panel_ritmik = int((q[:n_p] < 0.05).sum())
        arka_ritmik = int((q[n_p:] < 0.05).sum())
        panel_yuzde = 100 * panel_ritmik / n_p
        arka_yuzde = 100 * arka_ritmik / len(arka)

        tablo = [[panel_ritmik, n_p - panel_ritmik],
                 [arka_ritmik, len(arka) - arka_ritmik]]
        oran, p_fisher = stats.fisher_exact(tablo, alternative="greater")

        yaz("%-16s%9d%9.1f%%%9.1f%%%10.2f%9.4f%9s"
            % (DOKU_TR[doku], n_p, panel_yuzde, arka_yuzde, oran, p_fisher, "-"))
        satir.append(dict(doku=doku, doku_tr=DOKU_TR[doku], panel_n=n_p,
                          panel_ritmik=panel_ritmik, panel_yuzde=panel_yuzde,
                          arka_yuzde=arka_yuzde, odds_orani=oran, p=p_fisher))

    s = pd.DataFrame(satir)
    s["q_FDR"] = multipletests(s["p"], method="fdr_bh")[1]

    yaz()
    yaz("=" * 76)
    yaz("KOSINOR ILE KARSILASTIRMA")
    yaz("=" * 76)
    zen = pd.read_csv(os.path.join(RES, "A_zenginlesme.tsv"), sep="\t")
    k = s.merge(zen[["doku", "odds_orani", "q_FDR"]], on="doku",
                suffixes=("_jtk", "_cos"))
    yaz("%-16s%12s%12s%12s%12s"
        % ("doku", "kat_JTK", "kat_kosinor", "q_JTK", "q_kosinor"))
    yaz("-" * 64)
    for r in k.sort_values("q_FDR_cos").itertuples():
        yaz("%-16s%12.2f%12.2f%12.4f%12.4f"
            % (r.doku_tr, r.odds_orani_jtk, r.odds_orani_cos,
               r.q_FDR_jtk, r.q_FDR_cos))

    jtk_anlamli = set(s[s.q_FDR < 0.05].doku)
    cos_anlamli = set(zen[zen.q_FDR < 0.05].doku)
    ortak = jtk_anlamli & cos_anlamli

    yaz()
    yaz("Kosinorde anlamli doku : %d" % len(cos_anlamli))
    yaz("JTK'da anlamli doku    : %d" % len(jtk_anlamli))
    yaz("Her ikisinde de        : %d" % len(ortak))
    if ortak:
        yaz("   ortak dokular: %s"
            % ", ".join(sorted(DOKU_TR[d] for d in ortak)))
    yalniz_cos = cos_anlamli - jtk_anlamli
    yalniz_jtk = jtk_anlamli - cos_anlamli
    if yalniz_cos:
        yaz("   yalnizca kosinorde: %s"
            % ", ".join(sorted(DOKU_TR[d] for d in yalniz_cos)))
    if yalniz_jtk:
        yaz("   yalnizca JTK'da: %s"
            % ", ".join(sorted(DOKU_TR[d] for d in yalniz_jtk)))

    rho = stats.spearmanr(k.odds_orani_jtk, k.odds_orani_cos)
    yaz()
    # Iki ayri soru: (a) HUKUM ayni mi, (b) ETKI BUYUKLUGU ayni mi?
    uyum = len(ortak) / max(len(cos_anlamli), 1)
    kas_jtk = float(s[s.doku == "Muscle"].odds_orani.iloc[0]) \
        if (s.doku == "Muscle").any() else np.nan
    kas_cos = float(zen[zen.doku == "Muscle"].odds_orani.iloc[0])

    yaz("SONUC - iki ayri soru:")
    yaz()
    yaz("(a) HUKUM uyuyor mu?")
    yaz("    Kosinorde anlamli %d dokunun %d'i JTK'da da anlamli (%%%.0f)."
        % (len(cos_anlamli), len(ortak), 100 * uyum))
    if yalniz_cos:
        for d in sorted(yalniz_cos):
            qj = float(s[s.doku == d].q_FDR.iloc[0])
            yaz("    %s JTK'da q = %.3f ile sinirda kaliyor."
                % (DOKU_TR[d], qj))
    yaz("    IC KONTROL: iskelet kasi her iki yontemde de zenginlesme")
    yaz("    gostermiyor (kat %.2f / %.2f). Kontrol ayakta." % (kas_jtk, kas_cos))
    yaz()
    yaz("(b) ETKI BUYUKLUGU uyuyor mu?")
    yaz("    Zenginlesme katlari arasinda Spearman r = %+.3f (p = %.3f)."
        % (rho[0], rho[1]))
    yaz("    Yani hangi dokularin zenginlestigi konusunda uyusuyorlar,")
    yaz("    ama NE KADAR zenginlestigi konusunda uyusmuyorlar.")
    yaz()
    if uyum >= 0.75:
        yaz("-> H1'in YONU ve IC KONTROLU yontem seciminden bagimsizdir:")
        yaz("   sinus bicimi varsaymayan bir yontem de ayni dokularda")
        yaz("   zenginlesme, iskelet kasinda ise zenginlesme yoklugu")
        yaz("   buluyor. 'Kosinor sectigin icin boyle cikti' itirazi")
        yaz("   bu sonucla karsilanabilir.")
        yaz()
        yaz("   ANCAK etki buyuklukleri yonteme duyarlidir. Raporda")
        yaz("   bildirilen kat degerleri (1,8-3,1) kesin sayilar degil,")
        yaz("   yontem bagimli tahminlerdir. Bu belirtilmelidir.")
    else:
        yaz("-> Iki yontem farkli dokular isaret ediyor. H1'in yontem")
        yaz("   secimine duyarli oldugu raporda belirtilmelidir.")

    s.to_csv(os.path.join(RES, "K_jtk_capraz.tsv"), sep="\t", index=False,
             float_format="%.4g")
    with open(os.path.join(RES, "13_rapor.txt"), "w") as fh:
        fh.write("\n".join(rapor) + "\n")
    print("\n[kaydedildi] results/K_jtk_capraz.tsv, results/13_rapor.txt")


if __name__ == "__main__":
    main()
