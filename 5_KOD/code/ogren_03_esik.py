import pandas as pd
from scipy.stats import fisher_exact
tum = pd.read_csv("results/cosinor_all.tsv.gz", sep="\t")
panel = pd.read_csv("data/gene_panel.csv")
print(tum.shape)
print(panel.shape)
genler = set()
for hücre in panel["gen_fare"].dropna():
    for m in hücre.split(";"):
        genler.add(m.strip())
print(len(genler))
karaciger = tum[tum["doku"] == "Liver"]
print(len(karaciger))
secili = karaciger["gen_fare"].isin(genler)
ilac_genleri = karaciger[secili]
diger_genler = karaciger[~secili]
print(len(ilac_genleri))
print(len(diger_genler))
Esik = 1.2
ilac_ritmik = (ilac_genleri["q_FDR"] < 0.05) & (ilac_genleri["tepe_dip_kat"] >= Esik)
print(ilac_ritmik.sum())
diger_ritmik = (diger_genler["q_FDR"] < 0.05) & (diger_genler["tepe_dip_kat"] >= Esik)
print(diger_ritmik.sum())
a = ilac_ritmik.sum()
b = len(ilac_genleri) - a
c = diger_ritmik.sum()
d = len(diger_genler) - c
oran, p = fisher_exact([[a, b], [c, d]], alternative="greater")
print(oran, p)
for sayi in [5, 10, 20]:
    iki_kati = sayi * 2
    print(sayi, iki_kati)