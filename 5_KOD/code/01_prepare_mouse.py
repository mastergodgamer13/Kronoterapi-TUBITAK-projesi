#!/usr/bin/env python3
"""
01 - Fare 12-organ sirkadiyen atlasinin hazirlanmasi
Veri: GEO GSE54650 (Zhang et al. 2014 PNAS) - Affymetrix Mouse Gene 1.0 ST,
      12 organ x 24 zaman noktasi (CT18 -> CT64, 2 saat aralikla) = 288 ornek.

Cikti: results/mouse_expr_log2.tsv  (gen x ornek, log2 ifade)
       results/mouse_samples.tsv    (ornek meta verisi: doku, CT, CT_mod24)
"""
import gzip
import os
import re
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw", "mouse_atlas")
OUT = os.path.join(ROOT, "results")
os.makedirs(OUT, exist_ok=True)

MATRIX = os.path.join(RAW, "GSE54650_series_matrix.txt.gz")
ANNOT = os.path.join(RAW, "GPL6246.annot.gz")

# Doku kisaltmalarinin Turkce/Ingilizce karsiliklari
DOKU = {
    "Adr": ("Adrenal", "adrenal bezi"),
    "Aor": ("Aorta", "aort"),
    "BFat": ("BrownFat", "kahverengi yag"),
    "Bstm": ("Brainstem", "beyin sapi"),
    "Cer": ("Cerebellum", "beyincik"),
    "Hrt": ("Heart", "kalp"),
    "Hyp": ("Hypothalamus", "hipotalamus"),
    "Kid": ("Kidney", "bobrek"),
    "Liv": ("Liver", "karaciger"),
    "Lun": ("Lung", "akciger"),
    "Mus": ("Muscle", "iskelet kasi"),
    "WFat": ("WhiteFat", "beyaz yag"),
}


def read_titles(path):
    """Seri matris basligindan ornek adlarini ve GSM kimliklerini okur."""
    titles, gsms = None, None
    with gzip.open(path, "rt", errors="replace") as fh:
        for line in fh:
            if line.startswith("!Sample_title"):
                titles = [x.strip('"') for x in line.rstrip("\n").split("\t")[1:]]
            elif line.startswith("!Sample_geo_accession"):
                gsms = [x.strip('"') for x in line.rstrip("\n").split("\t")[1:]]
            elif line.startswith("!series_matrix_table_begin"):
                break
    if titles is None or gsms is None:
        sys.exit("HATA: seri matris basligi okunamadi.")
    return titles, gsms


def read_matrix(path):
    """series_matrix_table bolumunu DataFrame olarak okur (probe x GSM)."""
    with gzip.open(path, "rt", errors="replace") as fh:
        for line in fh:
            if line.startswith("!series_matrix_table_begin"):
                break
        df = pd.read_csv(fh, sep="\t", index_col=0, comment="!", low_memory=False)
    df.index = df.index.astype(str).str.strip('"')
    df.columns = [c.strip('"') for c in df.columns]
    return df.apply(pd.to_numeric, errors="coerce")


def read_annot(path):
    """GPL6246 anotasyonu: probe ID -> gen sembolu."""
    with gzip.open(path, "rt", errors="replace") as fh:
        for line in fh:
            if line.startswith("!platform_table_begin"):
                break
        df = pd.read_csv(fh, sep="\t", low_memory=False, comment=None)
    df = df[df["ID"].notna()]
    df["ID"] = df["ID"].astype(str).str.strip()
    sym = df.set_index("ID")["Gene symbol"].dropna().astype(str).str.strip()
    # Bazi problar birden fazla gene esleniyor ("A///B"); ilkini aliyoruz
    sym = sym[sym != ""].str.split("///").str[0].str.strip()
    return sym


def main():
    print("[1/5] Seri matris basligi okunuyor...")
    titles, gsms = read_titles(MATRIX)
    meta = pd.DataFrame({"gsm": gsms, "title": titles})
    parsed = meta["title"].str.extract(r"^(?P<kod>[A-Za-z]+)_CT(?P<ct>\d+)$")
    if parsed["kod"].isna().any():
        sys.exit("HATA: ornek adi cozulemedi: %s"
                 % meta.loc[parsed["kod"].isna(), "title"].tolist()[:5])
    meta["doku_kod"] = parsed["kod"]
    meta["CT"] = parsed["ct"].astype(int)
    meta["CT_mod24"] = meta["CT"] % 24
    meta["doku"] = meta["doku_kod"].map(lambda k: DOKU[k][0])
    meta["doku_tr"] = meta["doku_kod"].map(lambda k: DOKU[k][1])
    print("    %d ornek, %d doku, zaman noktasi/doku: %s"
          % (len(meta), meta["doku"].nunique(),
             sorted(meta.groupby("doku").size().unique())))

    print("[2/5] Ifade matrisi okunuyor (20 MB, biraz surer)...")
    expr = read_matrix(MATRIX)
    print("    %d prob x %d ornek" % expr.shape)

    print("[3/5] Prob -> gen eslemesi...")
    sym = read_annot(ANNOT)
    common = expr.index.intersection(sym.index)
    expr = expr.loc[common]
    genes = sym.loc[common]
    print("    %d prob gen sembolune eslendi (%d tekil gen)"
          % (len(common), genes.nunique()))

    print("[4/5] log2 donusumu ve gen duzeyinde birlestirme...")
    # Degerler lineer RMA ciktisi; log2 aliyoruz
    expr = np.log2(expr.clip(lower=1.0))
    # Ayni gene ait problardan ortalama ifadesi en yuksek olani seciyoruz
    order = expr.mean(axis=1).sort_values(ascending=False).index
    expr = expr.loc[order]
    genes = genes.loc[order]
    keep = ~genes.duplicated(keep="first")
    expr = expr.loc[keep]
    expr.index = genes.loc[keep].values
    expr.index.name = "gen_fare"
    expr = expr.sort_index()

    # Sutunlari ornek adlarina cevir (Liv_CT22 gibi)
    gsm2title = dict(zip(meta["gsm"], meta["title"]))
    missing = [c for c in expr.columns if c not in gsm2title]
    if missing:
        sys.exit("HATA: eslenemeyen GSM: %s" % missing[:5])
    expr.columns = [gsm2title[c] for c in expr.columns]
    meta = meta.set_index("title").loc[list(expr.columns)].reset_index()

    print("[5/5] Kaydediliyor...")
    expr.to_csv(os.path.join(OUT, "mouse_expr_log2.tsv"), sep="\t",
                float_format="%.4f")
    meta.to_csv(os.path.join(OUT, "mouse_samples.tsv"), sep="\t", index=False)
    print("    results/mouse_expr_log2.tsv  (%d gen x %d ornek)" % expr.shape)
    print("    results/mouse_samples.tsv")

    # Hizli dogrulama: Arntl ve Dbp karacigerde zit fazda olmali
    for g in ["Arntl", "Dbp", "Per2", "Nr1d1", "Dpyd"]:
        if g in expr.index:
            liv = expr.loc[g, [c for c in expr.columns if c.startswith("Liv_")]]
            pk = liv.idxmax()
            print("    kontrol: %-6s karaciger tepe = %s (aralik %.2f log2)"
                  % (g, pk, liv.max() - liv.min()))


if __name__ == "__main__":
    main()
