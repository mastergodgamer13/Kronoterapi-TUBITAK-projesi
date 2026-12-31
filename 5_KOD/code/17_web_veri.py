#!/usr/bin/env python3
"""
17 - Etkilesimli web araci icin veri paketini uretir.

Tasarim karari: kosinor egrisi tamamen uc sayiyla (mesor, genlik, akrofaz)
belirlidir. Bu yuzden 21 bin genin HAM zaman serisini tasimaya gerek yok;
parametreleri tasimak yeterli ve iki buyukluk mertebesi daha kucuk.
Ham olcum noktalari yalnizca "saat genleri + ilac paneli" icin eklenir,
cunku orada egrinin veriye ne kadar uydugunu gostermek istiyoruz.

Cikti: web/veri/*.json
"""
import json
import os

import numpy as np
import pandas as pd

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(KOK, "results")
CIKTI = os.path.join(KOK, "web", "veri")
os.makedirs(CIKTI, exist_ok=True)


def oku(ad, **kw):
    return pd.read_csv(os.path.join(RES, ad), sep="\t", **kw)


def y(x, basamak):
    """NaN'i None yapan yuvarlayici (JSON'da NaN gecersizdir)."""
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return None
    return round(float(x), basamak)


def ys(x, basamak):
    """Saat yuvarlayicisi. Akrofaz dairesel bir buyukluktur: 23,999
    yuvarlanarak 24,00 olursa aralik disina cikar; 0,00'a sarmali."""
    v = y(x, basamak)
    if v is None:
        return None
    return 0.0 if v >= 24.0 else v


def m(x):
    """Metin alani: pandas'ta eksik deger NaN gelir, JSON'da gecersizdir."""
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return None
    return str(x)


def kaydet(ad, nesne):
    yol = os.path.join(CIKTI, ad)
    with open(yol, "w", encoding="utf-8") as f:
        # allow_nan=False: Python NaN/Infinity yazar ama tarayicinin
        # JSON.parse'i bunlari reddeder. Sessizce gecmesin, burada patlasin.
        json.dump(nesne, f, ensure_ascii=False, separators=(",", ":"),
                  allow_nan=False)
    return os.path.getsize(yol)


def main():
    print("=" * 62)
    print("17 - WEB VERI PAKETI")
    print("=" * 62)

    tum = oku("cosinor_all.tsv.gz")
    dokular = sorted(tum.doku.unique())
    doku_tr = dict(zip(tum.doku, tum.doku_tr))

    # --- 1) Gen dizini: tum dosyalar bu siraya gore indekslenir -----------
    genler = sorted(tum.gen_fare.unique())
    gen_idx = {g: i for i, g in enumerate(genler)}

    # --- 2) Doku basina kosinor parametreleri ----------------------------
    # Sutunlu dizi: [genIdx, mesor, genlik, akrofaz, q, kat]
    toplam = 0
    doku_boyut = {}
    for d in dokular:
        alt = tum[tum.doku == d]
        satir = [[gen_idx[g], y(m, 2), y(a, 3), ys(f, 2), y(q, 4), y(k, 2)]
                 for g, m, a, f, q, k in zip(
                     alt.gen_fare, alt.mesor, alt.genlik_log2,
                     alt.akrofaz_CT, alt.q_FDR, alt.tepe_dip_kat)]
        b = kaydet("doku_%s.json" % d, satir)
        doku_boyut[d] = b
        toplam += b
        print("  doku %-12s %6d gen  %6.0f KB" % (d, len(satir), b / 1024))

    # --- 3) Secili genlerin ham olcum noktalari --------------------------
    # Egrinin veriye uydugunu gosterebilmek icin: saat genleri + panel.
    saat = oku("cosinor_saat.tsv")
    panel = oku("cosinor_panel.tsv")
    secili = sorted(set(saat.gen_fare) | set(panel.gen_fare))
    ifade = pd.read_csv(os.path.join(RES, "mouse_expr_log2.tsv"),
                        sep="\t", index_col=0)
    ornek = pd.read_csv(os.path.join(RES, "mouse_samples.tsv"), sep="\t")

    seri = {}
    for d in dokular:
        o = ornek[ornek.doku == d].sort_values("CT")
        sut = [c for c in o.title if c in ifade.columns]
        zaman = [int(t) for t in o.set_index("title").loc[sut, "CT_mod24"]]
        gen_veri = {}
        for g in secili:
            if g in ifade.index:
                gen_veri[g] = [y(v, 3) for v in ifade.loc[g, sut].values]
        seri[d] = {"CT": zaman, "gen": gen_veri}
    b = kaydet("seri.json", seri)
    toplam += b
    print("  ham seri      %6d gen  %6.0f KB" % (len(secili), b / 1024))

    # --- 3b) 3B faz bulutu ------------------------------------------------
    # Yalnizca ritmik (q<0,05) kayitlar. Uc boyut: aci=akrofaz,
    # yaricap=genlik, yukseklik=doku. Panel genleri ayri isaretlenir.
    panel_fare = set(panel.gen_fare)
    rit = tum[(tum.q_FDR < 0.05) & tum.genlik_log2.notna()]
    bulut = {}
    for d in dokular:
        alt = rit[rit.doku == d]
        bulut[d] = [[gen_idx[g], ys(f, 2), y(a, 3), 1 if g in panel_fare else 0]
                    for g, f, a in zip(alt.gen_fare, alt.akrofaz_CT,
                                       alt.genlik_log2)]
    b = kaydet("bulut.json", bulut)
    toplam += b
    print("  3B bulut      %6d nokta %6.0f KB" % (len(rit), b / 1024))

    # --- 4) Ust veri: her sey tek dosyada --------------------------------
    zeng = oku("A_zenginlesme.tsv")
    ccd = oku("D_ccd.tsv")
    neg = oku("I_negatif_kontrol.tsv")
    pen = oku("C_zamanlama_penceresi.tsv")
    sira = oku("J_ilac_siralamasi.tsv")
    gen_panel = pd.read_csv(os.path.join(KOK, "data", "gene_panel.csv"))

    # Panelin kosinor parametreleriyle birlesmis hali: V(t) hesaplayicinin
    # girdisi. Rol, agirligin isaretini belirler.
    ARTIRAN = {"hedef", "aktivasyon", "alim", "kofaktor"}
    panel_kayit = []
    for r in panel.itertuples():
        panel_kayit.append({
            "ilac": m(r.ilac), "ilac_en": m(r.ilac_en), "sinif": m(r.sinif),
            "gen": m(r.gen_insan), "gen_fare": m(r.gen_fare), "rol": m(r.rol),
            "aciklama": m(r.aciklama), "doku": m(r.doku),
            "doku_tr": m(r.doku_tr),
            "agirlik": 1 if r.rol in ARTIRAN else -1,
            # V(t) minimumunu 0,25 saatlik izgarada ariyoruz; egri orada
            # cok duz oldugu icin 3 basamak yuvarlama minimumu bir adim
            # kaydirabiliyor. Panelde 6/5 basamak kullaniyoruz.
            "genlik": y(r.genlik_log2, 6), "akrofaz": ys(r.akrofaz_CT, 5),
            "q": y(r.q_FDR, 4), "kat": y(r.tepe_dip_kat, 2),
        })

    meta = {
        "uretim": "17_web_veri.py",
        "dokular": [{"kod": d, "tr": m(doku_tr[d])} for d in dokular],
        "genler": genler,
        "saat_genleri": sorted(saat.gen_fare.unique().tolist()),
        "zenginlesme": [
            {"doku": m(r.doku), "tr": m(r.doku_tr),
             "panel_yuzde": y(r.panel_yuzde, 1),
             "genom_yuzde": y(r.genom_yuzde, 1), "kat": y(r.odds_orani, 2),
             "q": y(r.q_FDR, 4), "n": int(r.panel_n)}
            for r in zeng.itertuples()],
        "ccd": [
            {"kohort": m(r.kohort), "tr": m(r.kanser_tr),
             "doku": m(r.esdeger_normal_doku),
             "n_tumor": int(r.n_tumor), "n_normal": int(r.n_normal),
             "ccd_tumor": y(r.CCD_tumor, 3), "ccd_normal": y(r.CCD_normal, 3),
             "dccd": y(r.dCCD, 3), "q": y(r.q_dCCD, 4),
             "rastgele": y(r.rastgele_CCD_ortanca, 3), "pay": y(r.pay, 3)}
            for r in ccd.itertuples()],
        "negatif_kontrol": [
            {"ilac": m(r.ilac), "doku": m(r.doku), "n_gen": int(r.n_gen),
             "gercek": y(r.gercek_genlik, 4), "sahte": y(r.sahte_ortalama, 4),
             "z": y(r.z, 2), "q": y(r.q, 3)}
            for r in neg.itertuples()],
        "pencere": [
            {"ilac": m(r.ilac), "doku": m(r.doku), "tr": m(r.doku_tr),
             "n_gen": int(r.n_ritmik_gen), "guvenli_CT": y(r.en_guvenli_CT, 2),
             "guvenli_insan": m(r.en_guvenli_insan_saati),
             "riskli_CT": y(r.en_riskli_CT, 2),
             "kaldirac": y(r.zamanlama_kaldiraci_log2, 4),
             "pencere": y(r.guvenli_pencere_saat, 1)}
            for r in pen.itertuples()],
        "siralama": [
            {"ilac": m(r.ilac), "doku": m(r.doku), "skor": y(r.skor, 3)}
            for r in sira.itertuples()],
        "panel": panel_kayit,
        "panel_ham": len(gen_panel),
    }
    b = kaydet("meta.json", meta)
    toplam += b
    print("  meta          %6d kayit %6.0f KB" % (len(panel_kayit), b / 1024))

    print("-" * 62)
    print("TOPLAM: %.1f MB (%d dosya)" % (toplam / 1048576, len(dokular) + 2))
    print("Not: sayfa acilista yalnizca meta.json yukler (~%.0f KB);" %
          (os.path.getsize(os.path.join(CIKTI, "meta.json")) / 1024))
    print("     doku dosyalari kullanici doku sectiginde indirilir.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
