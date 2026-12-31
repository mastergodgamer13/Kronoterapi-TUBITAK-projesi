#!/usr/bin/env python3
"""
OGRENME BETIGI 1 - Kosinor regresyonu, adim adim

Bu betik hattin kendisi DEGILDIR. Hattaki 02_cosinor.py tum genleri ayni
anda, vektorlestirilmis halde isler ve okumasi zordur. Bu betik ise TEK bir
gen icin ayni hesabi, her ara adimi yazdirarak yapar.

Nasil calistirilir:
    ./.venv/bin/python code/ogren_01_kosinor.py
    ./.venv/bin/python code/ogren_01_kosinor.py Arntl Liver
    ./.venv/bin/python code/ogren_01_kosinor.py Dpyd Liver

Sonunda, kendi hesabini hattin sonucuyla karsilastirir. Ikisi tutmazsa
bir yerde hata var demektir.

Betigin icinde SORU ile isaretlenmis yerler var. Onlari okumadan gecme;
juri tam oralari soracak.
"""
import sys

import os

import numpy as np
import pandas as pd
from scipy import stats

# Betik hangi klasorden calistirilirsa calistirilsin dogru yeri bulsun
KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(KOK, "results")


def ayrac(baslik):
    print("\n" + "=" * 72)
    print(baslik)
    print("=" * 72)


def main():
    gen = sys.argv[1] if len(sys.argv) > 1 else "Dbp"
    doku = sys.argv[2] if len(sys.argv) > 2 else "Liver"

    # ================================================================
    ayrac("ADIM 0 - Veriyi al")
    # ================================================================
    e = pd.read_csv(os.path.join(RES, "mouse_expr_log2.tsv"), sep="\t", index_col=0)
    if gen not in e.index:
        print(f"'{gen}' bu veri kumesinde yok. Ornek genler: Dbp, Arntl, "
              f"Nr1d1, Per2, Cry1, Dpyd, Tyms")
        return

    # Bu dokunun sutunlari "Liv_CT18" bicimindedir.
    DOKULAR = {"Liver": "Liv", "Kidney": "Kid", "Heart": "Hrt", "Lung": "Lun",
            "Muscle": "Mus", "Adrenal": "Adr", "Aorta": "Aor",
            "BrownFat": "BFat", "WhiteFat": "WFat", "Brainstem": "Bstm",
            "Cerebellum": "Cer", "Hypothalamus": "Hyp"}
    if doku not in DOKULAR:
        print(f"'{doku}' diye bir doku yok. Secenekler:")
        print("   " + ", ".join(sorted(DOKULAR)))
        return
    kisa = DOKULAR[doku]
    cols = [c for c in e.columns if c.startswith(kisa + "_")]
    t = np.array([float(c.split("CT")[1]) for c in cols])
    sira = np.argsort(t)
    cols = [cols[i] for i in sira]
    t = t[sira]
    y = e.loc[gen, cols].values.astype(float)
    n = len(t)

    print(f"Gen: {gen}   Doku: {doku}   Olcum sayisi: n = {n}")
    print(f"Zaman araligi: CT{t.min():.0f} -> CT{t.max():.0f}, "
          f"{t[1] - t[0]:.0f} saat aralikla")
    print("\n  CT : " + " ".join(f"{x:5.0f}" for x in t))
    print("  y  : " + " ".join(f"{x:5.2f}" for x in y))
    print("\nNOT: y degerleri log2 olceginde. log2'de 1 birim = 2 kat.")
    print("SORU: Neden CT18'den basliyor, CT0'dan degil? (Deney tasarimi;")
    print("      ilk 18 saat hayvanlarin karanliga uyum suresidir.)")

    # ================================================================
    ayrac("ADIM 1 - Modeli dogrusallastir")
    # ================================================================
    w = 2 * np.pi / 24
    print("Aradigimiz model:    y(t) = M + A*cos(2*pi*(t - phi)/24)")
    print("Burada phi PARANTEZ ICINDE -> dogrusal degil, cozmesi zor.")
    print("\ncos(a-b) = cos(a)cos(b) + sin(a)sin(b) acilimini uygularsak:")
    print("    y = M + b1*cos(w*t) + b2*sin(w*t)        w = 2*pi/24")
    print("\nArtik cos(w*t) ve sin(w*t) BILINEN sayilar; M, b1, b2 ise duz")
    print("carpanlar. Bu siradan coklu dogrusal regresyon.")

    X = np.column_stack([np.ones(n), np.cos(w * t), np.sin(w * t)])
    print("\nTasarim matrisi X (ilk 6 satir):")
    print("     1      cos(wt)   sin(wt)")
    for i in range(6):
        print(f"  {X[i, 0]:5.1f}   {X[i, 1]:8.4f}  {X[i, 2]:8.4f}")
    print(f"  ... ({n} satir)")

    # ================================================================
    ayrac("ADIM 2 - En kucuk kareler ile coz")
    # ================================================================
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    M, b1, b2 = beta
    print(f"M  = {M:9.4f}   (MESOR: orta cizgi, genin ortalama ifadesi)")
    print(f"b1 = {b1:9.4f}   (kosinus bileseni)")
    print(f"b2 = {b2:9.4f}   (sinus bileseni)")
    print(f"\nKontrol: M, y'nin ortalamasina cok yakin olmali -> "
          f"ort(y) = {y.mean():.4f}")

    # ================================================================
    ayrac("ADIM 3 - Genlik ve akrofazi geri cikar")
    # ================================================================
    A = np.hypot(b1, b2)
    phi = (np.arctan2(b2, b1) * 24 / (2 * np.pi)) % 24
    kat = 2 ** (2 * A)
    print(f"A   = sqrt(b1^2 + b2^2) = {A:.4f}      (genlik, log2 biriminde)")
    print(f"phi = atan2(b2,b1)*24/2pi mod 24 = {phi:.2f}   (akrofaz, CT)")
    print(f"\nTepe/dip kat farki = 2^(2A) = 2^{2*A:.3f} = {kat:.2f} kat")
    print("  (Tepeden dibe 2A log2 birim var; 2 uzeri bu = kat farki.)")
    print("\nSORU: Neden atan2, neden arctan(b2/b1) degil?")
    print("      arctan bolme yapar ve ISARETI kaybeder. (-1.5, +1.2) ile")
    print("      (+1.5, -1.2) ayni orani verir ama 12 SAAT farkli fazlardir.")
    print("      atan2 iki argumani ayri alir, dogru ceyregi bulur.")

    # ================================================================
    ayrac("ADIM 4 - 'Bu gercek mi?' -> F testi")
    # ================================================================
    y_tahmin = X @ beta
    ss_tam = ((y - y_tahmin) ** 2).sum()
    ss_bos = ((y - y.mean()) ** 2).sum()
    print("Iki modeli yaristiriyoruz:")
    print(f"  BOS model (y = M, sadece ortalama)   -> SS = {ss_bos:8.3f}  "
          f"[1 parametre]")
    print(f"  TAM model (y = M + b1cos + b2sin)    -> SS = {ss_tam:8.3f}  "
          f"[3 parametre]")
    print(f"\nKosinus eklemek hatayi {ss_bos:.1f} -> {ss_tam:.1f} dusurdu.")
    print("Ama HERHANGI iki parametre eklemek hatayi biraz dusurur.")
    print("Soru: bu dusus, iki parametrenin bedeline deger mi?")

    df1, df2 = 2, n - 3
    F = ((ss_bos - ss_tam) / df1) / (ss_tam / df2)
    p = stats.f.sf(F, df1, df2)
    print(f"\n  F = [(SS_bos - SS_tam)/{df1}] / [SS_tam/{df2}]")
    print(f"    = [({ss_bos:.3f} - {ss_tam:.3f})/{df1}] / "
          f"[{ss_tam:.3f}/{df2}]")
    print(f"    = {F:.2f}")
    print(f"\n  p = {p:.3e}   (sd = {df1} ve {df2})")
    print(f"\nAciklanan varyans orani R^2 = {1 - ss_tam/ss_bos:.3f}")

    # ================================================================
    ayrac("ADIM 5 - Coklu test duzeltmesi (neden p yetmez)")
    # ================================================================
    tum = pd.read_csv(os.path.join(RES, "cosinor_all.tsv.gz"), sep="\t")
    bu = tum[(tum["gen_fare"] == gen) & (tum["doku"] == doku)]
    n_gen = tum[tum["doku"] == doku].shape[0]
    print(f"Bu dokuda test edilen gen sayisi: {n_gen:,}")
    print(f"Hepsi tamamen duz olsaydi bile, rastgele "
          f"{n_gen:,} x 0,05 = {int(n_gen*0.05):,} gen")
    print("p < 0,05 verirdi. Hepsi yanlis pozitif olurdu.")
    print("\nBenjamini-Hochberg duzeltmesi bunu onarir: p degerlerini")
    print("siralar, sirasindaki yerine gore cezalandirir ve q uretir.")
    print("q < 0,05 demek: 'ritmik dediklerimin en fazla %5'i yanlistir.'")
    print("\nSORU: Neden Bonferroni degil? Bonferroni esigi")
    print(f"      0,05/{n_gen:,} = {0.05/n_gen:.2e} olurdu; bu kadar kati bir")
    print("      esik gercek ritimlerin cogunu kacirirdi. BH gucu korur.")

    # ================================================================
    ayrac("ADIM 6 - Kendi hesabini hattin sonucuyla karsilastir")
    # ================================================================
    if len(bu) == 0:
        print("Bu gen hattin ciktisinda yok (muhtemelen dusuk ifade filtresi).")
        return
    r = bu.iloc[0]
    satirlar = [
        ("akrofaz (CT)", phi, r["akrofaz_CT"], 0.01),
        ("genlik A", A, r["genlik_log2"], 0.0001),
        ("kat farki", kat, r["tepe_dip_kat"], 0.01),
        ("p degeri", p, r["p"], None),
    ]
    print(f"{'olcut':<16}{'benim hesabim':>16}{'hattin sonucu':>16}"
          f"{'durum':>10}")
    print("-" * 58)
    hepsi_ok = True
    for ad, benim, hat, tol in satirlar:
        if tol is None:
            ok = abs(benim - hat) / max(hat, 1e-300) < 0.01
        else:
            ok = abs(benim - hat) < tol
        hepsi_ok &= ok
        print(f"{ad:<16}{benim:>16.5g}{hat:>16.5g}{'OK' if ok else 'FARKLI':>10}")

    q = r["q_FDR"]
    ritmik = (q < 0.05) and (kat >= 1.2)
    print(f"\nq (BH duzeltilmis) = {q:.3e}")
    print(f"Ritmik olma olcutu: q < 0,05  VE  kat >= 1,2")
    print(f"   q < 0,05 ?      {'EVET' if q < 0.05 else 'HAYIR'}")
    print(f"   kat >= 1,2 ?    {'EVET' if kat >= 1.2 else 'HAYIR'}  "
          f"({kat:.2f})")
    print(f"\n   -> {gen} / {doku}: "
          f"{'RITMIK' if ritmik else 'RITMIK DEGIL'}")

    print("\n" + ("Hesabin hatla birebir tutuyor." if hepsi_ok
                  else "DIKKAT: bir yerde fark var, incele."))

    # ================================================================
    ayrac("DENE")
    # ================================================================
    print("Simdi bunlari kendin calistir ve sonuclari yorumla:")
    print(f"  ./.venv/bin/python code/ogren_01_kosinor.py Arntl Liver")
    print("      -> Dbp ile arasinda ~12 saat faz farki olmali. Neden?")
    print(f"  ./.venv/bin/python code/ogren_01_kosinor.py Dpyd Liver")
    print("      -> 5-FU kronoterapisinin ders kitabi gerekcesi. Ritmik mi?")
    print(f"  ./.venv/bin/python code/ogren_01_kosinor.py Dpyd BrownFat")
    print("      -> Ayni gen, baska doku. Fark ne?")
    print(f"  ./.venv/bin/python code/ogren_01_kosinor.py Arntl Muscle")
    print("      -> Iskelet kasi ic kontrolumuzdu. Saat geni burada ne yapiyor?")


if __name__ == "__main__":
    main()
