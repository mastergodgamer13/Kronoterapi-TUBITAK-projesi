#!/usr/bin/env python3
"""
12 - KRONOTERAPI ADAYLIGI SIRALAMASI

Projenin olcum ciktilarini tek bir KARAR CIKTISINA donusturur:
"Bu ilaclardan hangileri kronoterapi denemesi icin oncelikli adaydir?"

ONEMLI UYARI - skor nasil kuruldu:
Betik 11 (negatif kontrol), hicbir ilacin V(t) genliginin ayni buyuklukteki
rastgele ritmik gen kumelerinden anlamli olarak ayrilmadigini gosterdi.
Bu nedenle siralama HAM V(t) GENLIGINE gore YAPILMAZ - oyle yapmak
gurultuyu siralamak olurdu. Bunun yerine, her bileseni kendi arka planina
gore normallestirilmis dort olcut kullanilir:

  1. RITIM KANITI      panel genlerinin o dokuda ritmik olma orani,
                       genom geneline bolunmus (zenginlesme kati)
  2. ARKA PLAN USTU    V(t) genliginin, eslestirilmis rastgele kumelere
                       gore z skoru (betik 11'den)
  3. DOKU KRITIKLIGI   o dokunun ilacin doz kisitlayici toksisitesindeki
                       rolu (elle atanmis, 0-1)
  4. KANIT TABANI      ilac icin yayimlanmis kronoterapi verisi var mi

Skor = bu dortlunun agirlikli toplami. Agirliklar KEYFIDIR ve asagida
aciktan yazilmistir; degistirilirse siralama degisir. Bu bir KESIN
ONCELIK LISTESI DEGIL, hipotez uretme aracidir.

Cikti: results/J_ilac_siralamasi.tsv, results/12_rapor.txt
"""
import os

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
DATA = os.path.join(ROOT, "data")

# --- AGIRLIKLAR (keyfi; degistirilirse siralama degisir) --------------
W_RITIM = 0.35
W_ARKAPLAN = 0.30
W_DOKU = 0.20
W_KANIT = 0.15

# --- Dokunun ilacin doz kisitlayici toksisitesindeki rolu -------------
# 1,0 = doz kisitlayici toksisitenin ana organi
# 0,6 = onemli ama doz kisitlayici degil
# 0,3 = metabolizma/atilim organi
KRITIKLIK = {
    ("Sisplatin", "Kidney"): 1.0,
    ("Doksorubisin", "Heart"): 1.0,
    ("Bleomisin", "Lung"): 1.0,
    ("Metotreksat", "Kidney"): 1.0,
    ("Gemsitabin", "Liver"): 0.6,
    ("Irinotekan", "Liver"): 0.6,
    ("5-Florourasil", "Liver"): 0.6,
    ("Kapesitabin", "Liver"): 0.6,
    ("Oksaliplatin", "Liver"): 0.3,
    ("Sitarabin", "Liver"): 0.6,
    ("Siklofosfamid", "Liver"): 0.6,
    ("6-Merkaptopurin", "Liver"): 0.6,
    ("Etoposid", "Liver"): 0.3,
    ("Temozolomid", "Liver"): 0.3,
    ("Paklitaksel", "Liver"): 0.3,
    ("Dosetaksel", "Liver"): 0.3,
    ("Vinkristin", "Liver"): 0.3,
    ("Karboplatin", "Kidney"): 0.6,
}

# --- Yayimlanmis kronoterapi kaniti ----------------------------------
# 1,0 = randomize klinik calisma
# 0,6 = hayvan kronotoksisite calismasi
# 0,2 = yalnizca hipotez / derleme onerisi
# 0,0 = bilinen veri yok
KANIT = {
    "5-Florourasil": 1.0,
    "Oksaliplatin": 1.0,
    "Sisplatin": 0.6,
    "Doksorubisin": 0.2,
}

rapor = []


def yaz(s=""):
    print(s)
    rapor.append(s)


def olcekle(x):
    """0-1 araligina getirir; tum degerler esitse 0,5 dondurur."""
    x = np.asarray(x, float)
    if np.nanmax(x) - np.nanmin(x) < 1e-12:
        return np.full_like(x, 0.5)
    return (x - np.nanmin(x)) / (np.nanmax(x) - np.nanmin(x))


def main():
    win = pd.read_csv(os.path.join(RES, "C_zamanlama_penceresi.tsv"), sep="\t")
    zen = pd.read_csv(os.path.join(RES, "A_zenginlesme.tsv"), sep="\t")
    neg_yol = os.path.join(RES, "I_negatif_kontrol.tsv")
    if not os.path.exists(neg_yol):
        print("Once 11_negatif_kontrol.py calistirilmali.")
        return
    neg = pd.read_csv(neg_yol, sep="\t")

    df = win.merge(neg[["ilac", "doku", "z", "q"]], on=["ilac", "doku"],
                   how="left")
    df = df.merge(zen[["doku", "odds_orani"]], on="doku", how="left")

    # Yalnizca farmakolojik olarak anlamli ilac-doku ciftleri degerlendirilir.
    # Aksi halde (orn. sisplatin + beyin sapi) toksisiteyle ilgisi olmayan
    # bir doku yuksek skor alabilir; bu bir yapay sonuc olurdu.
    once = len(df)
    df = df[[(i, d) in KRITIKLIK for i, d in zip(df.ilac, df.doku)]].copy()
    atilan = once - len(df)
    df["kritiklik"] = [KRITIKLIK[(i, d)] for i, d in zip(df.ilac, df.doku)]
    df["kanit"] = [KANIT.get(i, 0.0) for i in df.ilac]

    df["s_ritim"] = olcekle(df["odds_orani"])
    df["s_arkaplan"] = olcekle(df["z"].fillna(df["z"].min()))
    df["s_doku"] = df["kritiklik"]
    df["s_kanit"] = df["kanit"]
    df["skor"] = (W_RITIM * df.s_ritim + W_ARKAPLAN * df.s_arkaplan
                  + W_DOKU * df.s_doku + W_KANIT * df.s_kanit)

    # Her ilac icin en iyi doku
    en_iyi = (df.sort_values("skor", ascending=False)
                .groupby("ilac", as_index=False).first()
                .sort_values("skor", ascending=False).reset_index(drop=True))

    yaz("=" * 78)
    yaz("KRONOTERAPI ADAYLIGI SIRALAMASI")
    yaz("=" * 78)
    yaz("Agirliklar: ritim %.2f | arka plan ustu %.2f | doku %.2f | kanit %.2f"
        % (W_RITIM, W_ARKAPLAN, W_DOKU, W_KANIT))
    yaz("Bu agirliklar KEYFIDIR. Degistirilirse siralama degisir.")
    yaz()
    yaz("Degerlendirmeye yalnizca farmakolojik olarak anlamli ilac-doku")
    yaz("ciftleri alindi; %d ilgisiz cift elendi (orn. sisplatin + beyin sapi)."
        % atilan)
    yaz()
    yaz("%-4s%-17s%-13s%7s%8s%9s%8s%9s"
        % ("#", "ilac", "doku", "skor", "ritim", "arkapln", "doku", "kanit"))
    yaz("-" * 78)
    for i, r in enumerate(en_iyi.itertuples(), 1):
        yaz("%-4d%-17s%-13s%7.3f%8.2f%9.2f%8.2f%9.2f"
            % (i, r.ilac, r.doku_tr, r.skor, r.s_ritim, r.s_arkaplan,
               r.s_doku, r.s_kanit))

    yaz()
    yaz("=" * 78)
    yaz("ILK UC ADAY - gerekce")
    yaz("=" * 78)
    for i, r in enumerate(en_iyi.head(3).itertuples(), 1):
        saat = r.en_guvenli_insan_saati
        yaz("%d. %s (%s)" % (i, r.ilac, r.doku_tr))
        yaz("   ongorulen en guvenli saat : %s" % saat)
        yaz("   ritmik gen sayisi         : %d" % r.n_ritmik_gen)
        yaz("   dokudaki zenginlesme      : %.2f kat" % r.odds_orani)
        yaz("   arka plan ustu z          : %+.2f" % (r.z if pd.notna(r.z) else 0))
        yaz("   yayimlanmis kanit         : %s"
            % ("randomize klinik calisma" if r.kanit >= 1.0 else
               "hayvan calismasi" if r.kanit >= 0.6 else
               "yalnizca hipotez" if r.kanit > 0 else "yok"))
        yaz()

    yaz("=" * 78)
    yaz("BU SIRALAMANIN SINIRLARI")
    yaz("=" * 78)
    yaz("1. Betik 11, hicbir ilacin V(t) genliginin rastgele ritmik gen")
    yaz("   kumelerinden anlamli ayrilmadigini gosterdi (q >= 0,05, hepsi).")
    yaz("   Dolayisiyla 'arka plan ustu' bileseni ZAYIF bir sinyaldir.")
    yaz("2. Doku kritikligi ve kanit tabani ELLE atanmistir; farmakoloji")
    yaz("   bilgisine dayanir ama olculmus degildir.")
    yaz("3. Agirliklar keyfidir.")
    yaz("4. Siralama, kronoterapi ETKINLIGINI ongormez; yalnizca hangi")
    yaz("   ilaclarin DENENMEYE deger oldugunu onerir.")
    yaz()
    yaz("-> Bu liste bir SONUC degil, bir HIPOTEZ URETME aracidir.")

    df.sort_values("skor", ascending=False).to_csv(
        os.path.join(RES, "J_ilac_siralamasi.tsv"), sep="\t", index=False,
        float_format="%.4g")
    with open(os.path.join(RES, "12_rapor.txt"), "w") as fh:
        fh.write("\n".join(rapor) + "\n")
    print("\n[kaydedildi] results/J_ilac_siralamasi.tsv, results/12_rapor.txt")


if __name__ == "__main__":
    main()
