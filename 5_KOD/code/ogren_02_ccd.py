#!/usr/bin/env python3
"""
OGRENME BETIGI 2 - CCD ve dCCD, adim adim

Bu betik hattin kendisi DEGILDIR. Hattaki 04_tcga_ccd.py 11 kohortu birden
isler ve 1000 permutasyon dondurur. Bu betik ise TEK bir kohort icin ayni
hesabi, her ara adimi yazdirarak yapar.

Nasil calistirilir:
    ./.venv/bin/python code/ogren_02_ccd.py
    ./.venv/bin/python code/ogren_02_ccd.py LUSC      (en guclu bozulma)
    ./.venv/bin/python code/ogren_02_ccd.py PRAD      (tek istisna)

Icinde SORU ile isaretli yerler var; juri tam oralari soracak.
"""
import os
import sys

import numpy as np
import pandas as pd
from scipy import stats

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(KOK, "results")
DATA = os.path.join(KOK, "data")
HAM = os.path.join(DATA, "raw", "tcga")

N_PERM = 200           # ogretim icin 200 (hatta 1000 kullaniliyor)
RNG = np.random.default_rng(20261211)


def ayrac(b):
    print("\n" + "=" * 72)
    print(b)
    print("=" * 72)


def ccd_hesapla(M_ornek, M_ref, alt):
    """Iki korelasyon matrisi arasindaki Oklid uzakligi (alt ucgen)."""
    return float(np.sqrt(np.nansum((M_ornek[alt] - M_ref[alt]) ** 2)))


def kor_matris(X):
    """Genler x ornekler matrisinden Spearman korelasyon matrisi."""
    return pd.DataFrame(X).T.corr(method="spearman").values


def main():
    kohort = (sys.argv[1] if len(sys.argv) > 1 else "LIHC").upper()

    # ================================================================
    ayrac("ADIM 0 - Cozulemeyen sorun")
    # ================================================================
    print("TCGA tumor ornekleri ameliyathaneden geliyor ve HANGI SAATTE")
    print("alindigi kayitli DEGIL. Her hastadan tek ornek var.")
    print("\nKosinor icin zaman serisi gerekir. Burada o yok.")
    print("Yani tumorde RITIM OLCEMEYIZ. Bu teknik bir eksiklik degil,")
    print("verinin dogasinda olan bir sinir.")
    print("\nCOZUM: faz yerine ORUNTU olc.")

    # ================================================================
    ayrac("ADIM 1 - Referans oruntu (fareden)")
    # ================================================================
    ref = pd.read_csv(os.path.join(RES, "D_referans_matris.tsv"),
                      sep="\t", index_col=0)
    genler = list(ref.columns)          # FARE adlari: Arntl, Dbp, ...
    M_ref = ref.values
    n_g = len(genler)

    # Referans fareden geldigi icin fare adlari tasir; TCGA ise insan
    # adlari kullanir (Arntl -> ARNTL). Eslemeyi clock_genes.csv verir.
    sg = pd.read_csv(os.path.join(DATA, "clock_genes.csv"))
    FARE2INSAN = dict(zip(sg.gen_fare, sg.gen_insan))
    insan_adlari = [FARE2INSAN[g] for g in genler]

    print(f"12 cekirdek saat geni (fare adi): {', '.join(genler)}")
    print(f"TCGA'daki karsiliklari (insan)  : {', '.join(insan_adlari)}")
    print(f"\nReferans matris {n_g}x{n_g}. Farenin 12 organindaki ikili")
    print("Spearman korelasyonlarinin Fisher-z ortalamasi (agirlik n-3).")
    print("\nSaatin mantigi soyle bir oruntu dayatir:")
    for a, b, bekle in [("Arntl", "Dbp", "negatif (zit kol)"),
                        ("Arntl", "Npas2", "pozitif (ayni kol)"),
                        ("Per1", "Per2", "pozitif (ayni kol)")]:
        if a in genler and b in genler:
            v = ref.loc[a, b]
            isaret = "negatif" if v < 0 else "pozitif"
            ok = "OK" if isaret in bekle else "BEKLENMEDIK"
            print(f"   {a:<6}-{b:<6} rho = {v:+.2f}   beklenen: {bekle:<20} {ok}")
    print("\nSORU: Referans neden fareden, insandan degil?")
    print("      Cunku test verimiz INSAN. Referansi da insandan kursaydik")
    print("      kendi kendimizi dogrulamis olurduk. Egitim ve test verisi")
    print("      ayri olmali.")

    # ================================================================
    ayrac("ADIM 2 - Matrisi vektore cevir")
    # ================================================================
    alt_tam = np.tril(np.ones((n_g, n_g), bool), -1)
    alt = alt_tam
    print(f"Matris {n_g}x{n_g} = {n_g*n_g} hucre.")
    print("Ama simetrik (rho[A,B] = rho[B,A]) ve kosegeni hep 1.")
    print(f"Gercek bilgi sadece ALT UCGENDE: {n_g}*{n_g-1}/2 = {alt.sum()} sayi.")
    print(f"\nYani her doku artik {alt.sum()} boyutlu uzayda BIR NOKTA.")
    print("\nSORU: Neden sadece alt ucgen? Ust ucgen ayni bilgiyi tekrar")
    print("      ederdi; kosegen ise her zaman 1'dir, bilgi tasimaz.")

    # ================================================================
    ayrac(f"ADIM 3 - {kohort} verisini yukle")
    # ================================================================
    yol = os.path.join(HAM, f"TCGA.{kohort}.HiSeqV2.gz")
    if not os.path.exists(yol):
        mevcut = sorted(f.split(".")[1] for f in os.listdir(HAM)
                        if f.endswith(".gz"))
        print(f"'{kohort}' indirilmemis. Mevcut kohortlar:")
        print("   " + ", ".join(mevcut))
        return

    X = pd.read_csv(yol, sep="\t", index_col=0)
    eksik = [h for h in insan_adlari if h not in X.index]
    if eksik:
        print(f"UYARI: {eksik} bu kohortta yok; bu genler atlanacak.")
    # Referansla AYNI SIRADA olmalari sart - yoksa yanlis cift karsilasir
    kullan = [h for h in insan_adlari if h in X.index]
    secim = [i for i, h in enumerate(insan_adlari) if h in X.index]
    X = X.loc[kullan]
    M_ref = M_ref[np.ix_(secim, secim)]
    n_g = len(kullan)

    # TCGA barkodunun 14-15. karakteri ornek tipini verir: 01=tumor, 11=normal
    tip = pd.Series([c[13:15] for c in X.columns], index=X.columns)
    tumor = X.loc[:, tip.isin(["01", "02", "03"])]
    normal = X.loc[:, tip == "11"]
    print(f"Kohort {kohort}: {tumor.shape[1]} tumor, {normal.shape[1]} normal")
    print("\n(Ornek tipi barkodun 14-15. karakterinden okunur:")
    print(" 01 = primer tumor, 11 = bitisik normal doku.)")
    if normal.shape[1] < 30:
        print(f"\nDIKKAT: normal sayisi 30'un altinda, hat bu kohortu eler.")

    # ================================================================
    ayrac("ADIM 4 - CCD: referanstan uzaklik")
    # ================================================================
    alt = np.tril(np.ones((n_g, n_g), bool), -1)   # gen sayisi kirpilmis olabilir
    M_t = kor_matris(tumor.values)
    M_n = kor_matris(normal.values)
    ccd_t = ccd_hesapla(M_t, M_ref, alt)
    ccd_n = ccd_hesapla(M_n, M_ref, alt)
    print("CCD = sqrt( toplam (rho_ornek - rho_referans)^2 )")
    print(f"      yani {alt.sum()} boyutlu uzayda iki nokta arasi Oklid uzakligi.\n")
    print(f"   CCD(normal) = {ccd_n:.3f}")
    print(f"   CCD(tumor)  = {ccd_t:.3f}")
    print(f"   dCCD = {ccd_t:.3f} - {ccd_n:.3f} = {ccd_t - ccd_n:+.3f}")
    print("\ndCCD > 0  ->  tumorun saati normalden DAHA BOZUK")
    print("\nSORU: Neden Oklid uzakligi?")
    print("      Durust cevap: Shilts ve ark. (2018) bunu kullandi, biz")
    print("      yontemi replike ettik. Oklid tum gen ciftlerine esit agirlik")
    print("      verir ve buyuk sapmalari kareledigi icin fazladan cezalandirir.")
    print("      Manhattan uzakligi da kullanilabilirdi. BU BIR SECIMDIR.")

    # ================================================================
    ayrac("ADIM 5 - Olcek: 4,2 buyuk mu kucuk mu?")
    # ================================================================
    d = pd.read_csv(os.path.join(RES, "D_ccd.tsv"), sep="\t")
    rk = d[d.kohort == kohort]
    rastgele = rk.rastgele_CCD_ortanca.iloc[0] if len(rk) else np.nan
    print("Tek basina bir CCD degeri anlamsizdir. Iki capa koyuyoruz:\n")
    print(f"   Rastgele 12 gen (saatle alakasiz) : {rastgele:.2f}")
    print(f"   Bu kohortun normali               : {ccd_n:.2f}")
    print(f"   Bu kohortun tumoru                : {ccd_t:.2f}")
    print("\nNormal doku rastgele duzeyin BELIRGIN ALTINDA olmali -> saat")
    print("oruntusu gercekten korunuyor demektir. Tumor ise rastgeleye")
    print("dogru kayar. Bu karsilastirma olmadan sayilar havada kalirdi.")

    # ================================================================
    ayrac(f"ADIM 6 - Bu fark gercek mi? ({N_PERM} permutasyon)")
    # ================================================================
    print("F testi kullanamayiz: CCD'nin teorik dagilimi yok.")
    print("Onun yerine dagilimi VERIDEN uretiyoruz:\n")
    print("   1) tumor/normal etiketlerini KARISTIR")
    print("   2) sahte dCCD hesapla")
    print(f"   3) bunu {N_PERM} kez tekrarla\n")

    hepsi = pd.concat([tumor, normal], axis=1).values
    n_t = tumor.shape[1]
    sahte = np.empty(N_PERM)
    for i in range(N_PERM):
        p = RNG.permutation(hepsi.shape[1])
        a = kor_matris(hepsi[:, p[:n_t]])
        b = kor_matris(hepsi[:, p[n_t:]])
        sahte[i] = ccd_hesapla(a, M_ref, alt) - ccd_hesapla(b, M_ref, alt)
        if (i + 1) % 50 == 0:
            print(f"      ...{i + 1}/{N_PERM}")

    gercek = ccd_t - ccd_n
    buyuk = int((sahte >= gercek).sum())
    p_val = (buyuk + 1) / (N_PERM + 1)
    print(f"\n   Sahte dCCD dagilimi: ortalama {sahte.mean():+.3f}, "
          f"sd {sahte.std():.3f}")
    print(f"   Gercek dCCD        : {gercek:+.3f}")
    print(f"   Gercegi gecen sahte sayisi: {buyuk} / {N_PERM}")
    print(f"\n   p = (b+1)/(m+1) = ({buyuk}+1)/({N_PERM}+1) = {p_val:.4f}")
    print("\nSORU: Neden +1 var (Phipson & Smyth 2010)?")
    print(f"      Hicbir sahte gercegi gecmezse ham hesap p = 0/{N_PERM} = 0")
    print("      verir. Ama p = 0 IMKANSIZDIR - sadece bu kadar denemede")
    print(f"      gormedin demektir. +1 duzeltmesi p'yi en dusuk 1/{N_PERM+1}")
    print("      degerinde tutar; 'sonsuz kesinlik' iddiasini engeller.")

    # ================================================================
    ayrac("ADIM 7 - Hattin sonucuyla karsilastir")
    # ================================================================
    if len(rk) == 0:
        print(f"{kohort} hattin ciktisinda yok (muhtemelen normal sayisi < 30).")
        return
    r = rk.iloc[0]
    print(f"{'olcut':<16}{'benim hesabim':>16}{'hattin sonucu':>16}{'durum':>10}")
    print("-" * 58)
    hepsi_ok = True
    for ad, benim, hat in [("CCD normal", ccd_n, r.CCD_normal),
                           ("CCD tumor", ccd_t, r.CCD_tumor),
                           ("dCCD", gercek, r.dCCD)]:
        ok = abs(benim - hat) < 0.01
        hepsi_ok &= ok
        print(f"{ad:<16}{benim:>16.4f}{hat:>16.4f}{'OK' if ok else 'FARKLI':>10}")
    print(f"\n{'p (bu betik, ' + str(N_PERM) + ' perm)':<34}{p_val:>10.4f}")
    print(f"{'p (hat, 1000 perm)':<34}{r.p_dCCD:>10.4f}")
    print(f"{'q (11 kohort BH duzeltmeli)':<34}{r.q_dCCD:>10.4f}")
    print("\n(p degerleri birebir tutmaz - permutasyon rastgeledir ve sayilari")
    print(" farkli. Ayni BUYUKLUK MERTEBESINDE olmalari yeterlidir.)")
    print("\n" + ("CCD hesabin hatla 0,01 toleransi icinde tutuyor."
                  if hepsi_ok else
                  "DIKKAT: CCD degerlerinde fark var, incele."))

    sonuc = "BOZULMUS" if r.q_dCCD < 0.05 else "ANLAMLI FARK YOK"
    print(f"\n   -> {kohort} ({r.kanser_tr}): saat oruntusu {sonuc}")

    # ================================================================
    ayrac("DENE")
    # ================================================================
    print("  ./.venv/bin/python code/ogren_02_ccd.py LUSC")
    print("      -> En guclu bozulma (dCCD 1,79). Normal ile tumor farki buyuk.")
    print("  ./.venv/bin/python code/ogren_02_ccd.py PRAD")
    print("      -> Tek istisna (dCCD 0,01). Shilts ve ark. da prostati en")
    print("         dusuk grupta bildirmisti. Istisnanin da tutmasi, bunun")
    print("         bagimsiz bir replikasyon oldugunun kanitidir.")
    print("  ./.venv/bin/python code/ogren_02_ccd.py THCA")
    print("      -> Orta siddette (dCCD 0,57). Sinirda bir ornek.")


if __name__ == "__main__":
    main()
