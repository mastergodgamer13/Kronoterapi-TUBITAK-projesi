#!/usr/bin/env python3
"""
08 - Ilac-gen panelinin bagimsiz veri tabanlariyla dogrulanmasi

Panel el ile derlendigi icin, iki bagimsiz ve halka acik otoriteye karsi
programatik olarak dogrulanir:

  1) HGNC (HUGO Gene Nomenclature Committee, rest.genenames.org)
     -> Her insan gen sembolu GUNCEL ve ONAYLI mi? Eskimis veya yanlis
        yazilmis sembolleri yakalar.
  2) DGIdb (Drug Gene Interaction Database, dgidb.org)
     -> Panelde iddia edilen ilac-gen iliskisi, kurate edilmis bir veri
        tabaninda KAYITLI mi?

Onemli sinirlilik: DGIdb agirlikli olarak ilac HEDEFLERINI ve tasiyicilari
kapsar; metabolizma enzimlerinin bir kismi (ozellikle yolak uyesi olup
dogrudan etkilesim kaydi bulunmayanlar) DGIdb'de gorunmeyebilir. Bu nedenle
"DGIdb'de yok" demek "iliski yanlis" demek DEGILDIR; yalnizca iliskinin bu
veri tabaninda dogrudan kayitli olmadigini gosterir. Sonuclar bu ayrimla
raporlanir.

Cikti: results/G_panel_dogrulama.tsv
       data/gene_panel_dogrulanmis.csv  (hgnc_id ve dogrulama sutunlari eklenmis)
"""
import json
import os
import sys
import time
import ssl
import urllib.error
import urllib.request

import certifi
import pandas as pd

# macOS'ta Python'un sistem kok sertifikalarina erisimi yoktur; certifi
# paketindeki guncel CA demeti kullanilir. Bu olmadan tum HTTPS istekleri
# SSLCertVerificationError ile basarisiz olur.
SSL_BAGLAM = ssl.create_default_context(cafile=certifi.where())

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
RES = os.path.join(ROOT, "results")

HGNC = "https://rest.genenames.org/fetch/symbol/%s"
DGIDB = "https://dgidb.org/api/graphql"
BEKLE = 0.34          # saniye; sunucuya kibar davran
ZAMAN_ASIMI = 45

# Panelde Turkce yazilan ilac adlarinin DGIdb'deki (Ingilizce, buyuk harf)
# karsiliklari. Eslesme buyuk/kucuk harf duyarsiz ve kismi yapilir.
ILAC_ESLEME = {
    "5-Florourasil": ["FLUOROURACIL"],
    "Kapesitabin": ["CAPECITABINE"],
    "Sisplatin": ["CISPLATIN"],
    "Oksaliplatin": ["OXALIPLATIN"],
    "Karboplatin": ["CARBOPLATIN"],
    "Doksorubisin": ["DOXORUBICIN"],
    "Irinotekan": ["IRINOTECAN"],
    "Etoposid": ["ETOPOSIDE"],
    "Siklofosfamid": ["CYCLOPHOSPHAMIDE"],
    "Gemsitabin": ["GEMCITABINE"],
    "Sitarabin": ["CYTARABINE"],
    "Metotreksat": ["METHOTREXATE"],
    "Paklitaksel": ["PACLITAXEL"],
    "Dosetaksel": ["DOCETAXEL"],
    "6-Merkaptopurin": ["MERCAPTOPURINE"],
    "Vinkristin": ["VINCRISTINE"],
    "Bleomisin": ["BLEOMYCIN"],
    "Temozolomid": ["TEMOZOLOMIDE"],
}


def getir(url, veri=None, basliklar=None):
    istek = urllib.request.Request(
        url, data=veri,
        headers=basliklar or {"Accept": "application/json"})
    for deneme in range(3):
        try:
            with urllib.request.urlopen(istek, timeout=ZAMAN_ASIMI,
                                        context=SSL_BAGLAM) as y:
                return json.loads(y.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            if deneme == 2:
                print("    [uyari] istek basarisiz: %s" % e, file=sys.stderr)
                return None
            time.sleep(1.5 * (deneme + 1))
    return None


def hgnc_sorgula(sembol):
    """Gen sembolunun HGNC'de onayli olup olmadigini dondurur."""
    y = getir(HGNC % sembol)
    if not y:
        return dict(hgnc_onayli="sorgulanamadi", hgnc_id="", hgnc_adi="")
    dok = y.get("response", {}).get("docs", [])
    if not dok:
        return dict(hgnc_onayli="HAYIR", hgnc_id="", hgnc_adi="")
    d = dok[0]
    return dict(hgnc_onayli="evet" if d.get("status") == "Approved" else
                str(d.get("status", "?")),
                hgnc_id=d.get("hgnc_id", ""),
                hgnc_adi=d.get("name", ""))


def dgidb_sorgula(sembol):
    """Genin DGIdb'de kayitli ilac etkilesimlerinin adlarini dondurur."""
    sorgu = ('{genes(names:["%s"]){nodes{name interactions{drug{name}}}}}'
             % sembol)
    y = getir(DGIDB, veri=json.dumps({"query": sorgu}).encode(),
              basliklar={"Content-Type": "application/json",
                         "Accept": "application/json"})
    if not y:
        return None
    try:
        dugumler = y["data"]["genes"]["nodes"]
    except (KeyError, TypeError):
        return None
    if not dugumler:
        return []
    ilaclar = set()
    for d in dugumler:
        for et in d.get("interactions", []):
            ad = (et.get("drug") or {}).get("name")
            if ad:
                ilaclar.add(ad.upper())
    return sorted(ilaclar)


def main():
    panel = pd.read_csv(os.path.join(DATA, "gene_panel.csv"))
    genler = sorted(panel["gen_insan"].unique())
    print("Panel: %d ilac-gen kaydi, %d tekil insan geni"
          % (len(panel), len(genler)))
    print("HGNC ve DGIdb sorgulaniyor (%d gen, ~%d saniye)...\n"
          % (len(genler), int(len(genler) * BEKLE * 2 + 20)))

    kayit = {}
    for i, g in enumerate(genler, 1):
        h = hgnc_sorgula(g)
        time.sleep(BEKLE)
        d = dgidb_sorgula(g)
        time.sleep(BEKLE)
        kayit[g] = dict(h, dgidb_ilaclar=d)
        durum = "?" if d is None else ("%d ilac" % len(d))
        print("  [%2d/%d] %-9s HGNC:%-13s %-7s %s"
              % (i, len(genler), g, h["hgnc_onayli"], durum, h["hgnc_adi"][:44]))

    # --- kayit bazinda dogrulama
    satir = []
    for r in panel.itertuples():
        k = kayit[r.gen_insan]
        hedef = ILAC_ESLEME.get(r.ilac, [])
        dl = k["dgidb_ilaclar"]
        if dl is None:
            dg = "sorgulanamadi"
        elif any(any(h in x for h in hedef) for x in dl):
            dg = "evet"
        elif len(dl) == 0:
            dg = "gen DGIdb'de yok"
        else:
            dg = "bu ilac icin kayit yok"
        satir.append(dict(
            ilac=r.ilac, gen_insan=r.gen_insan, gen_fare=r.gen_fare, rol=r.rol,
            hgnc_onayli=k["hgnc_onayli"], hgnc_id=k["hgnc_id"],
            hgnc_adi=k["hgnc_adi"],
            dgidb_dogrulama=dg,
            dgidb_toplam_ilac=(len(dl) if dl is not None else "")))
    dog = pd.DataFrame(satir)
    dog.to_csv(os.path.join(RES, "G_panel_dogrulama.tsv"), sep="\t", index=False)

    # --- zenginlestirilmis panel
    ek = dog[["ilac", "gen_insan", "hgnc_id", "hgnc_onayli", "dgidb_dogrulama"]]
    yeni = panel.merge(ek, on=["ilac", "gen_insan"], how="left")
    yeni.to_csv(os.path.join(DATA, "gene_panel_dogrulanmis.csv"), index=False)

    # --- ozet
    print("\n" + "=" * 70)
    print("OZET")
    print("=" * 70)
    sm = dog.drop_duplicates("gen_insan")
    print("HGNC sembol dogrulamasi (%d tekil gen):" % len(sm))
    for k, v in sm["hgnc_onayli"].value_counts().items():
        print("   %-16s %d" % (k, v))
    kotu = sm[sm["hgnc_onayli"] != "evet"]["gen_insan"].tolist()
    if kotu:
        print("   >>> ONAYLI OLMAYAN SEMBOLLER: %s" % ", ".join(kotu))

    print("\nDGIdb ilac-gen iliskisi dogrulamasi (%d kayit):" % len(dog))
    vc = dog["dgidb_dogrulama"].value_counts()
    for k, v in vc.items():
        print("   %-24s %3d  (%%%.0f)" % (k, v, 100 * v / len(dog)))
    print("\nNot: DGIdb agirlikli olarak ilac hedeflerini ve tasiyicilari")
    print("kapsar. 'bu ilac icin kayit yok', iliskinin yanlis oldugunu degil,")
    print("DGIdb'de dogrudan kayitli olmadigini gosterir; bu kayitlar yolak")
    print("uyeligine ve farmakoloji literaturune dayanmaktadir.")

    print("\nRol bazinda DGIdb dogrulama orani:")
    t = (dog.assign(ok=dog["dgidb_dogrulama"].eq("evet"))
         .groupby("rol")["ok"].agg(["size", "sum"]))
    t["yuzde"] = 100 * t["sum"] / t["size"]
    print(t.sort_values("yuzde", ascending=False)
          .to_string(float_format=lambda x: "%.0f" % x))

    print("\n[kaydedildi] results/G_panel_dogrulama.tsv")
    print("[kaydedildi] data/gene_panel_dogrulanmis.csv")


if __name__ == "__main__":
    main()
