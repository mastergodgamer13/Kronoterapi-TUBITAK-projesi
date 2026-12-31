#!/usr/bin/env python3
"""
06 - Entegrasyon: tumorde saat bozulmasi (dCCD) ile ilac geni baglanti kaybi
     birlikte mi gidiyor? Normal doku zamanlama penceresiyle iliskisi.
"""
import os
import numpy as np, pandas as pd
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")

ccd = pd.read_csv(os.path.join(RES, "D_ccd.tsv"), sep="\t")
cup = pd.read_csv(os.path.join(RES, "E_baglanti_kohort.tsv"), sep="\t")
m = ccd.merge(cup[["kohort", "d_baglanti_panel", "d_baglanti_arkaplan",
                   "dusus_yuzde", "baglanti_normal", "baglanti_tumor"]],
              on="kohort")

rapor = []
def yaz(s=""):
    print(s); rapor.append(str(s))

yaz("=" * 76)
yaz("ENTEGRASYON: SAAT BOZULMASI ile ILAC GENI BAGLANTI KAYBI")
yaz("=" * 76)
yaz()
yaz(m[["kohort", "kanser_tr", "dCCD", "d_baglanti_panel", "dusus_yuzde"]]
    .sort_values("dCCD", ascending=False)
    .to_string(index=False, float_format=lambda x: "%.3g" % x))
yaz()
r_p = stats.pearsonr(m["dCCD"], m["d_baglanti_panel"])
r_s = stats.spearmanr(m["dCCD"], m["d_baglanti_panel"])
yaz("dCCD  vs  d_baglanti(panel):")
yaz("   Pearson  r = %+.3f   p = %.4f" % (r_p.statistic, r_p.pvalue))
yaz("   Spearman r = %+.3f   p = %.4f" % (r_s.statistic, r_s.pvalue))
yaz()
yaz("Beklenti: saat orüntüsü daha cok bozulan (dCCD yuksek) tumorlerde,")
yaz("ilac genlerinin saat baglantisi daha cok kopmali (d_baglanti negatif).")
yaz("Yani NEGATIF bir korelasyon beklenir.")
yaz()
yon = "beklentiyle UYUMLU" if r_p.statistic < 0 else "beklentiyle TERS"
anl = "istatistiksel olarak anlamli" if r_p.pvalue < 0.05 else "anlamli degil"
yaz("-> Gozlenen yon %s; iliski %s (n=%d kohort)." % (yon, anl, len(m)))
yaz()

# Panel dususu, arka plan dususunden farkli mi? (kohortlar arasi, eslestirilmis)
ok = m["d_baglanti_arkaplan"].notna()
w = stats.wilcoxon(m.loc[ok, "d_baglanti_panel"],
                   m.loc[ok, "d_baglanti_arkaplan"])
yaz("OZGULLUK KONTROLU (kohortlar arasi eslestirilmis):")
yaz("   panel dususu ortalama      : %+.4f" % m.loc[ok, "d_baglanti_panel"].mean())
yaz("   arka plan dususu ortalama  : %+.4f" % m.loc[ok, "d_baglanti_arkaplan"].mean())
yaz("   Wilcoxon p = %.3f" % w.pvalue)
yaz()
if w.pvalue >= 0.05:
    yaz("-> Ilac genlerindeki baglanti kaybi, rastgele genlerdekinden")
    yaz("   AYIRT EDILEMIYOR. Yani tumorde saat kontrolunun kaybi ilac")
    yaz("   genlerine OZGU degil, transkriptom genelinde gorulen bir olaydir.")
    yaz("   Bu, kronoterapi mantigi acisindan yine de onemlidir: ilac genleri")
    yaz("   de bu genel kayipa dahildir; ancak 'ilac genleri secici olarak")
    yaz("   hedef aliniyor' seklinde bir iddia verimizle desteklenmez.")
else:
    yaz("-> Ilac genlerindeki kayip arka plandan farklidir.")
# ---------------------------------------------------------------------
# TAVAN ETKISI: bir kohortta saat ne kadar bozulabilir, zaten ne kadar
# bozuk olduguna bagli mi?
#
# Normal dokunun CCD'si rastgele duzeye ne kadar yakinsa, "bozulacak yer"
# o kadar azdir. PRAD'in istisna olmasinin olasi aciklamasi budur.
# PAY = rastgele_CCD_ortanca - CCD_normal
# ---------------------------------------------------------------------
ccd["pay"] = ccd["rastgele_CCD_ortanca"] - ccd["CCD_normal"]
pr = stats.pearsonr(ccd["pay"], ccd["dCCD"])
sp = stats.spearmanr(ccd["pay"], ccd["dCCD"])
en_az = ccd.loc[ccd["pay"].idxmin()]

yaz()
yaz("=" * 70)
yaz("TAVAN ETKISI HIPOTEZI")
yaz("=" * 70)
yaz("PAY = rastgele CCD - normal CCD  ('bozulmak icin kalan yer')")
yaz()
yaz("%-8s%9s%10s%8s%9s" % ("kohort", "normal", "rastgele", "PAY", "dCCD"))
yaz("-" * 44)
for r in ccd.sort_values("dCCD", ascending=False).itertuples():
    yaz("%-8s%9.2f%10.2f%8.2f%9.2f"
        % (r.kohort, r.CCD_normal, r.rastgele_CCD_ortanca, r.pay, r.dCCD))
yaz()
yaz("PAY ile dCCD iliskisi (n = %d kohort):" % len(ccd))
yaz("   Pearson  r = %+.3f   p = %.4f" % (pr[0], pr[1]))
yaz("   Spearman r = %+.3f   p = %.4f" % (sp[0], sp[1]))
yaz()
yaz("En kucuk PAY: %s (%.2f), dCCD = %.3f" % (en_az.kohort, en_az.pay, en_az.dCCD))
yaz()
if pr[1] < 0.05:
    yaz("-> Iliski anlamli: bozulacak duzen ne kadar coksa o kadar bozuluyor.")
else:
    yaz("-> Iliski DOGRU YONDE ama ANLAMLI DEGIL (p >= 0,05). Yalnizca %d"
        % len(ccd))
    yaz("   kohortla bu testin gucu dusuktur. Bu nedenle tavan etkisi bir")
    yaz("   HIPOTEZDIR, gosterilmis bir aciklama degildir. Sinanmasi icin")
    yaz("   daha fazla kohort gerekir.")

ccd.to_csv(os.path.join(RES, "D_ccd.tsv"), sep="\t", index=False,
           float_format="%.4g")
m.to_csv(os.path.join(RES, "F_entegrasyon.tsv"), sep="\t", index=False,
         float_format="%.4g")
with open(os.path.join(RES, "06_rapor.txt"), "w") as fh:
    fh.write("\n".join(rapor) + "\n")
print("\n[kaydedildi] results/F_entegrasyon.tsv, results/06_rapor.txt")
