#!/usr/bin/env python3
"""
07 - Rapor ve poster sekilleri

Renk paleti erisilebilirlik acisindan dogrulanmistir (CVD Delta-E >= 8,
normal gorus Delta-E >= 15). Kontrast uyarisi, dogrudan etiketlerle ve
results/ klasorundeki tablolarla telafi edilmistir.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap
from scipy import stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results")
FIG = os.path.join(ROOT, "figures")
DATA = os.path.join(ROOT, "data")
os.makedirs(FIG, exist_ok=True)

# ----------------------------------------------------------------- stil
MAVI, TURUNCU, AKUA = "#257de0", "#f47230", "#00b894"
METIN, METIN2 = "#191919", "#666666"
IZGARA = "#e4e4e4"
DIVERGING = LinearSegmentedColormap.from_list(
    "mavi_gri_kirmizi", ["#257de0", "#dcdcdc", "#ec4647"])

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8.5,
    "axes.edgecolor": METIN2, "axes.linewidth": 0.7,
    "axes.labelcolor": METIN, "axes.titlesize": 9.5,
    "axes.titleweight": "bold", "axes.titlecolor": METIN,
    "text.color": METIN, "xtick.color": METIN2, "ytick.color": METIN2,
    "xtick.labelsize": 8, "ytick.labelsize": 8,
    "grid.color": IZGARA, "grid.linewidth": 0.6,
    "legend.frameon": False, "legend.fontsize": 8,
    "figure.dpi": 150, "savefig.dpi": 300,
    "savefig.bbox": "tight", "savefig.facecolor": "white",
})


def kaydet(fig, ad):
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(FIG, "%s.%s" % (ad, ext)))
    plt.close(fig)
    print("  [sekil] figures/%s.png (+pdf)" % ad)


def sadelestir(ax, dikey_izgara=False):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="x" if dikey_izgara else "y", zorder=0)
    ax.set_axisbelow(True)


# Doku adlarinin tam Turkce yazimi (veri dosyalarinda ASCII tutuldu)
TR = {"karaciger": "karaciğer", "bobrek": "böbrek", "akciger": "akciğer",
      "iskelet kasi": "iskelet kası", "beyaz yag": "beyaz yağ",
      "kahverengi yag": "kahverengi yağ", "beyin sapi": "beyin sapı",
      "hipotalamus": "hipotalamus", "beyincik": "beyincik", "kalp": "kalp",
      "aort": "aort", "adrenal": "adrenal bezi"}


# Kanser turlerinin tam Turkce adlari (uzun ve kisa biçim)
KANSER_UZUN = {
    "LUSC": "akciğer skuamöz hücreli karsinomu",
    "KIRP": "papiller böbrek karsinomu",
    "HNSC": "baş-boyun skuamöz karsinomu",
    "COAD": "kolon adenokarsinomu",
    "LUAD": "akciğer adenokarsinomu",
    "STAD": "mide adenokarsinomu",
    "BRCA": "meme karsinomu",
    "THCA": "tiroid karsinomu",
    "KIRC": "berrak hücreli böbrek karsinomu",
    "LIHC": "hepatoselüler karsinom",
    "PRAD": "prostat adenokarsinomu",
}
KANSER_KISA = {
    "LUSC": "akciğer\n(skuamöz)", "KIRP": "böbrek\n(papiller)",
    "HNSC": "baş-boyun", "COAD": "kolon", "LUAD": "akciğer\n(adeno)",
    "STAD": "mide", "BRCA": "meme", "THCA": "tiroid",
    "KIRC": "böbrek\n(berrak)", "LIHC": "karaciğer", "PRAD": "prostat",
}


def tr(ad):
    return TR.get(str(ad), str(ad))


def vir(x, basamak=2):
    """Sayiyi Turkce ondalik ayraciyla (virgul) bicimlendirir."""
    return ("%%.%df" % basamak % x).replace(".", ",")


def ct_to_insan(ct):
    return (np.asarray(ct, float) - 5.0) % 24.0


# ------------------------------------------------------------- veriler
allres = pd.read_csv(os.path.join(RES, "cosinor_all.tsv.gz"), sep="\t")
enr = pd.read_csv(os.path.join(RES, "A_zenginlesme.tsv"), sep="\t")
pan = pd.read_csv(os.path.join(RES, "cosinor_panel.tsv"), sep="\t")
saat = pd.read_csv(os.path.join(RES, "cosinor_saat.tsv"), sep="\t")
win = pd.read_csv(os.path.join(RES, "C_zamanlama_penceresi.tsv"), sep="\t")
ccd = pd.read_csv(os.path.join(RES, "D_ccd.tsv"), sep="\t")
cup = pd.read_csv(os.path.join(RES, "E_baglanti_kohort.tsv"), sep="\t")
expr = pd.read_csv(os.path.join(RES, "mouse_expr_log2.tsv"), sep="\t", index_col=0)
meta = pd.read_csv(os.path.join(RES, "mouse_samples.tsv"), sep="\t")

print("Sekiller uretiliyor...")

# ============================================================== SEKIL 1
# Ilac genleri genom genelinden daha sik ritmik mi?
e = enr.sort_values("panel_yuzde", ascending=True)
fig, ax = plt.subplots(figsize=(6.6, 4.3))
y = np.arange(len(e))
h = 0.36
ax.barh(y + h / 2, e["panel_yuzde"], height=h - 0.04, color=MAVI,
        label="Kemoterapi ilaç genleri", zorder=3)
ax.barh(y - h / 2, e["genom_yuzde"], height=h - 0.04, color="#c9c9c9",
        label="Genom geneli (karşılaştırma)", zorder=3)
for i, r in enumerate(e.itertuples()):
    ax.text(r.panel_yuzde + 0.4, i + h / 2, "%.0f%%" % r.panel_yuzde,
            va="center", ha="left", fontsize=7.5, color=MAVI, fontweight="bold")
    ax.text(r.genom_yuzde + 0.4, i - h / 2, "%.0f%%" % r.genom_yuzde,
            va="center", ha="left", fontsize=7.5, color=METIN2)
    if r.q_FDR < 0.05:
        ax.text(-1.2, i, "*", va="center", ha="center", fontsize=13,
                color=METIN, fontweight="bold")
ax.set_yticks(y)
ax.set_yticklabels([tr(d) for d in e["doku_tr"]])
ax.set_xlabel("24 saatlik ritim gösteren gen oranı (%)")
ax.set_title("Şekil 1. Kemoterapi hedef ve metabolizma genleri,\n"
             "genom genelinden 1,8–3,1 kat daha sık ritmiktir")
ax.set_xlim(-2.2, max(e["panel_yuzde"]) * 1.22)
ax.legend(loc="lower right")
sadelestir(ax, dikey_izgara=True)
ax.text(0.0, -0.20, "* Fisher kesin testi, BH-FDR q < 0,05.  Fare 12-organ "
        "sirkadiyen atlası (GSE54650, n = 24 zaman noktası/doku).",
        transform=ax.transAxes, fontsize=6.8, color=METIN2)
kaydet(fig, "sekil1_zenginlesme")

# ============================================================== SEKIL 2
# Saat genlerinin faz haritasi - yontemin dogrulanmasi
liv = saat[(saat["doku"] == "Liver") & (saat["q_FDR"] < 0.05)
           & (saat["genlik_log2"] >= 0.25)].copy()
liv = liv.sort_values("akrofaz_CT")
fig = plt.figure(figsize=(5.8, 6.4))
ax = fig.add_subplot(projection="polar")
ax.set_theta_zero_location("N")
ax.set_theta_direction(-1)
th = 2 * np.pi * liv["akrofaz_CT"] / 24
rr = liv["genlik_log2"]
poz = liv["kol"] == "pozitif"
ax.scatter(th[poz], rr[poz], s=46, color=MAVI, marker="o", zorder=3,
           edgecolor="white", linewidth=0.8, label="Pozitif kol (aktivatör)")
ax.scatter(th[~poz], rr[~poz], s=52, color=TURUNCU, marker="s", zorder=3,
           edgecolor="white", linewidth=0.8, label="Negatif kol (baskılayıcı)")
# Etiketleri kendi aci yonunde disa dogru yerlestir; boylece cakismazlar.
rmax = rr.max() * 1.42
# Akrofazi cok yakin olan dusuk genlikli genlerin etiketleri cakisiyordu;
# yalnizca ETIKET konumuna kucuk bir aci kaydirmasi uyguluyoruz (veri degismiyor).
ETIKET_KAYDIR = {"Hlf": -1.1, "Cry2": 1.1, "Tef": -1.0, "Per1": 1.0}
for _, r in liv.iterrows():
    a = 2 * np.pi * r["akrofaz_CT"] / 24
    a_et = 2 * np.pi * (r["akrofaz_CT"]
                        + ETIKET_KAYDIR.get(r["gen_fare"], 0.0)) / 24
    # dusuk genlikli genleri daha fazla disa it
    r_et = min(r["genlik_log2"] + 0.13 + 0.42 * (1 - r["genlik_log2"] / rr.max()),
               rmax * 0.97)
    ax.plot([a, a_et], [r["genlik_log2"], r_et - 0.045], color="#cfcfcf",
            linewidth=0.6, zorder=1)
    derece = np.degrees(a_et)
    ha = "left" if 0 < derece < 180 else ("right" if derece > 180 else "center")
    ax.text(a_et, r_et, r["gen_fare"], ha=ha, va="center", fontsize=7.6,
            color=METIN, zorder=5)
ax.set_xticks(2 * np.pi * np.arange(0, 24, 3) / 24)
ax.set_xticklabels(["CT%d" % t for t in range(0, 24, 3)], fontsize=7.5)
ax.set_ylim(0, rmax)
ax.set_yticks([0.5, 1.0, 1.5, 2.0])
ax.set_yticklabels(["0,5", "1,0", "1,5", "2,0 log2"], fontsize=7, color=METIN2)
ax.set_rlabel_position(28)
ax.grid(color=IZGARA, linewidth=0.6)
ax.spines["polar"].set_color(IZGARA)
ax.set_title("Şekil 2. Yöntemin doğrulanması: karaciğerde çekirdek saat\n"
             "genlerinin akrofazları (merkezden uzaklık = genlik)", pad=24)
ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.13), ncol=2)
fig.text(0.5, 0.012, "Pozitif ve negatif kol genleri saat kadranının zıt "
         "yarılarında toplanır; bu, literatürdeki fare\nkaraciğeri faz "
         "haritasıyla birebir uyumludur (Nr1d1 → Dbp → Per2 → Cry1 → Arntl).",
         ha="center", fontsize=6.8, color=METIN2)
fig.subplots_adjust(bottom=0.16)
kaydet(fig, "sekil2_saat_faz_haritasi")

# ============================================================== SEKIL 3
# Ornek ilac geni ritimleri + kosinor uyumu
ornek = [("Mthfr", "Liver", "5-FU/metotreksat kofaktörü"),
         ("Cda", "Liver", "gemsitabin/kapesitabin inaktivasyonu"),
         ("Abcb1a", "Liver", "P-glikoprotein, ilaç atılımı"),
         ("Xpa", "Kidney", "sisplatin-DNA onarımı (NER)"),
         ("Mt2", "Kidney", "metallotiyonein, platin bağlama"),
         ("Top2a", "Heart", "doksorubisin hedefi")]
fig, axes = plt.subplots(2, 3, figsize=(8.6, 4.8), sharex=True)
for ax, (g, doku, aciklama) in zip(axes.ravel(), ornek):
    cols = [c for c in expr.columns if c.startswith(
        {"Liver": "Liv", "Kidney": "Kid", "Heart": "Hrt"}[doku] + "_")]
    t = np.array([int(c.split("CT")[1]) for c in cols], float)
    y = expr.loc[g, cols].to_numpy(float)
    o = np.argsort(t % 24)
    r = pan[(pan["gen_fare"] == g) & (pan["doku"] == doku)].iloc[0]
    tt = np.linspace(0, 24, 200)
    fit = r["mesor"] + r["genlik_log2"] * np.cos(
        2 * np.pi * (tt - r["akrofaz_CT"]) / 24)
    ax.scatter(t[o] % 24, y[o], s=16, color=METIN2, zorder=3,
               edgecolor="white", linewidth=0.5)
    ax.plot(tt, fit, color=MAVI, linewidth=2, zorder=4)
    ax.axvline(r["akrofaz_CT"] % 24, color=TURUNCU, linewidth=1.4,
               linestyle="--", zorder=2)
    ax.axvspan(0, 12, color="#fafafa", zorder=0)
    ax.set_title("%s · %s" % (g, {"Liver": "karaciğer", "Kidney": "böbrek",
                                  "Heart": "kalp"}[doku]), fontsize=9)
    ax.set_ylim(min(y.min(), fit.min()) - 0.04 * (y.max() - y.min()),
                max(y.max(), fit.max()) + 0.42 * (y.max() - y.min()))
    ax.text(0.03, 0.97, "%s\nakrofaz CT%s · %s kat · q=%.0e"
            % (aciklama, vir(r["akrofaz_CT"] % 24, 1),
               vir(r["tepe_dip_kat"]), r["q_FDR"]),
            transform=ax.transAxes, fontsize=6.4, color=METIN2, va="top")
    ax.set_xlim(0, 24)
    ax.set_xticks(range(0, 25, 6))
    sadelestir(ax)
for ax in axes[1]:
    ax.set_xlabel("Sirkadiyen zaman (CT, saat)")
for ax in axes[:, 0]:
    ax.set_ylabel("İfade düzeyi (log2)")
fig.suptitle("Şekil 3. Kemoterapi ilaç genlerinin 24 saatlik ritimleri ve "
             "kosinör uyumları", fontsize=10.5, fontweight="bold", y=1.0)
fig.text(0.5, -0.035, "Noktalar: ölçülen ifade (2 saat aralıkla, 48 saat). "
         "Mavi eğri: kosinör modeli. Turuncu kesikli çizgi: akrofaz (tepe "
         "saati).\nAçık gri alan: farenin dinlenme dönemi (CT0–12).",
         ha="center", fontsize=6.8, color=METIN2)
fig.tight_layout()
kaydet(fig, "sekil3_ornek_ritimler")

# ============================================================== SEKIL 4
# V(t) hassasiyet egrileri ve guvenli pencere
yuk = np.load(os.path.join(RES, "C_Vt_egrileri.npy"), allow_pickle=True).item()
GRID, egriler = yuk["grid"], yuk["egriler"]
# Capalar: (ilac, doku, doku_tr, tur, capa, tip)
# FARE capalari, ayni (x-5) donusumu uygulanarak insan eksenine
# yerlestirilir; boylece fark saati korunur.
sec = [("5-Florourasil", "Liver", "karaciger_tr", "insan", (4.0,), "nokta",
        "Lévi ve ark. 1994"),
       ("Sisplatin", "Kidney", "bobrek_tr", "fare", (14.0,), "nokta",
        "Oda ve ark. 2014 (ZT14)"),
       ("Doksorubisin", "Heart", "kalp_tr", "insan", (3.0, 11.0), "pencere",
        "Cardiovasc Res 2025 (hipotez)")]
AD_TR = {"karaciger_tr": "karaciğer", "bobrek_tr": "böbrek", "kalp_tr": "kalp"}

fig, axes = plt.subplots(1, 3, figsize=(9.6, 3.6))
for ax, (ilac, doku, dk, tur, capa, tip, kyn) in zip(axes, sec):
    V = egriler[(ilac, doku)]
    r = win[(win["ilac"] == ilac) & (win["doku"] == doku)].iloc[0]
    hs = ct_to_insan(GRID)
    o = np.argsort(hs)
    ax.plot(hs[o], V[o], color=MAVI, linewidth=2, zorder=5)
    esik = V.min() + 0.10
    ax.fill_between(hs[o], V.min() - 0.02, V[o], where=V[o] <= esik,
                    color=AKUA, alpha=0.22, zorder=2)
    t_opt = ct_to_insan(r["en_guvenli_CT"])
    ax.axvline(t_opt, color=AKUA, linewidth=1.8, zorder=4)

    # INSAN capasi zaten insan saatindedir, donusturulmez.
    # FARE capasi, farki korumak icin modelle ayni (CT-5) donusumuyle
    # insan eksenine tasinir.
    capa_x = (tuple(ct_to_insan(np.array([c]))[0] for c in capa)
              if tur == "fare" else tuple(float(c) for c in capa))
    if tip == "nokta":
        ax.axvline(capa_x[0], color=TURUNCU, linewidth=1.8, ls="--", zorder=4)
        fark = abs((t_opt - capa_x[0] + 12) % 24 - 12)
        capa_metni = ("ZT%d ≡ %02d:00" % (int(capa[0]), int(capa_x[0]))
                      if tur == "fare" else "%02d:00" % int(capa[0]))
    else:
        a, b = capa_x
        ax.axvspan(a, b, color=TURUNCU, alpha=0.16, zorder=1)
        for v in (a, b):
            ax.axvline(v, color=TURUNCU, linewidth=1.3, ls="--", zorder=4)
        ic = ((t_opt - a) % 24) <= ((b - a) % 24)
        fark = 0.0 if ic else min(abs((t_opt - a + 12) % 24 - 12),
                                  abs((t_opt - b + 12) % 24 - 12))
        capa_metni = "%02d:00–%02d:00" % (int(capa[0]), int(capa[1]))

    ax.set_title("%s · %s" % (ilac, AD_TR[dk]), fontsize=9)
    ax.set_xlim(0, 24)
    alt, ust = V.min(), V.max()
    ax.set_ylim(alt - 0.05 * (ust - alt), ust + 0.52 * (ust - alt))
    ax.set_xticks(range(0, 25, 6))
    ax.set_xticklabels(["00", "06", "12", "18", "24"])
    ax.text(0.97, 0.97,
            "model:  %02d:%02d\nçapa:  %s\nfark:  %s sa"
            % (int(t_opt), int((t_opt % 1) * 60), capa_metni, vir(fark, 1)),
            transform=ax.transAxes, va="top", ha="right", fontsize=6.8,
            color=METIN, linespacing=1.45)
    ax.set_xlabel("Eşdeğer insan saati\n%d ritmik gen · %s kat · %s"
                  % (r["n_ritmik_gen"], vir(r["zamanlama_kat_farki"]), kyn),
                  fontsize=7.4)
    sadelestir(ax)

axes[0].set_ylabel("Normal doku hassasiyet skoru V(t)")
leg = [Line2D([], [], color=AKUA, lw=1.8, label="Model: en güvenli saat"),
       Line2D([], [], color=TURUNCU, lw=1.8, ls="--", label="Literatür çapası"),
       Line2D([], [], color=AKUA, lw=7, alpha=0.22, label="Güvenli pencere"),
       Line2D([], [], color=TURUNCU, lw=7, alpha=0.16, label="Çapa penceresi")]
axes[1].legend(handles=leg, loc="upper center", bbox_to_anchor=(0.5, -0.34),
               ncol=4, fontsize=7.4)
fig.suptitle("Şekil 4. Normal doku hassasiyet skoru ve öngörülen en güvenli "
             "uygulama penceresi", fontsize=10.5, fontweight="bold", y=1.04)
fig.text(0.5, -0.30,
         "V(t) düşükken normal dokunun korunaklı olması beklenir. Dört çapanın "
         "yalnızca biri (5-FU, 1,0 sa) açık bir isabettir; doksorubisin "
         "önerilen pencerenin 0,5 sa dışındadır;\nsisplatinde 8,8 saatlik "
         "sapma vardır. Fare çapası, farkı korumak için modelle aynı (CT−5) "
         "dönüşümüyle insan eksenine taşınmıştır. Çapalar zayıf olduğundan bu "
         "bir doğrulama değil,\nkeşifsel bir karşılaştırmadır (bkz. Tartışma).",
         ha="center", fontsize=6.6, color=METIN2)
fig.tight_layout()
kaydet(fig, "sekil4_zamanlama_penceresi")

# ============================================================== SEKIL 5
# Tumorde saat bozulmasi: delta-CCD
c = ccd.sort_values("dCCD")
fig, ax = plt.subplots(figsize=(6.6, 4.0))
y = np.arange(len(c))
renk = [MAVI if q < 0.05 else "#c9c9c9" for q in c["q_dCCD"]]
ax.barh(y, c["dCCD"], color=renk, height=0.62, zorder=3)
for i, r in enumerate(c.itertuples()):
    ax.text(r.dCCD + 0.035, i, "%s%s" % (vir(r.dCCD), "" if r.q_dCCD < 0.05 else " (a.d.)"),
            va="center", fontsize=7.5,
            color=MAVI if r.q_dCCD < 0.05 else METIN2,
            fontweight="bold" if r.q_dCCD < 0.05 else "normal")
ax.set_yticks(y)
ax.set_yticklabels(["%s · %s" % (r.kohort, KANSER_UZUN.get(r.kohort, r.kanser_tr))
                    for r in c.itertuples()], fontsize=7.5)
ax.axvline(0, color=METIN2, linewidth=0.8)
ax.set_xlabel("ΔCCD  =  CCD(tümör) − CCD(normal doku)")
ax.set_xlim(-0.08, c["dCCD"].max() * 1.28)
ax.set_title("Şekil 5. Saat genlerinin eş-ifade örüntüsü 11 kanser türünün\n"
             "tümünde tümörde bozulmuştur (ΔCCD > 0)")
sadelestir(ax, dikey_izgara=True)
ax.text(0.0, -0.25, "Mavi: BH-FDR q < 0,05 (10/11). a.d. = anlamlı değil. "
        "1000 permütasyon. Referans örüntü fare 12-organ atlasından\n"
        "kuruldu; eşleştirilmiş t testi p = 6,9×10⁻⁵. Prostatın istisna "
        "olması Shilts ve ark. (2018) bulgusuyla uyumludur.",
        transform=ax.transAxes, fontsize=6.8, color=METIN2)
kaydet(fig, "sekil5_dccd")

# ============================================================== SEKIL 6
# Korelasyon matrisleri: fare referansi / insan normal / insan tumor
import glob
SAAT12 = ["ARNTL", "CLOCK", "NPAS2", "CRY1", "CRY2", "PER1", "PER2", "PER3",
          "NR1D1", "NR1D2", "DBP", "TEF"]
REF = pd.read_csv(os.path.join(RES, "D_referans_matris.tsv"), sep="\t", index_col=0)
df = pd.read_csv(os.path.join(ROOT, "data", "raw", "tcga", "TCGA.LUSC.HiSeqV2.gz"),
                 sep="\t", index_col=0, low_memory=False)
kod = pd.Series([c[13:15] for c in df.columns], index=df.columns)
tum = list(kod[kod.isin(["01", "02", "03"])].index)
nrm = list(kod[kod == "11"].index)
Mn = stats.spearmanr(df.loc[SAAT12, nrm].to_numpy(float), axis=1).statistic
Mt = stats.spearmanr(df.loc[SAAT12, tum].to_numpy(float), axis=1).statistic
baslik = ["(a) Fare referansı\n12 sağlıklı organ",
          "(b) İnsan akciğer, normal doku\nTCGA-LUSC (n=51)",
          "(c) İnsan akciğer, tümör\nTCGA-LUSC (n=502)"]
fig, axes = plt.subplots(1, 3, figsize=(9.4, 3.6))
for ax, M, b in zip(axes, [REF.to_numpy(), Mn, Mt], baslik):
    im = ax.imshow(M, cmap=DIVERGING, vmin=-1, vmax=1)
    ax.set_xticks(range(12)); ax.set_yticks(range(12))
    ax.set_xticklabels([s.capitalize() for s in SAAT12], rotation=90, fontsize=6.2)
    ax.set_yticklabels([s.capitalize() for s in SAAT12], fontsize=6.2)
    ax.set_title(b, fontsize=8.5)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
cb = fig.colorbar(im, ax=axes, fraction=0.022, pad=0.015, ticks=[-1, -0.5, 0, 0.5, 1])
cb.set_label("Spearman korelasyonu", fontsize=7.5)
cb.ax.set_yticklabels(["−1", "−0,5", "0", "0,5", "1"], fontsize=7)
cb.outline.set_visible(False)
fig.suptitle("Şekil 6. Saat genlerinin eş-ifade örüntüsü: normal dokuda "
             "korunur, tümörde silinir", fontsize=10.5, fontweight="bold", y=1.02)
fig.text(0.5, -0.06, "Normal akciğer dokusundaki örüntü, fare referansının "
         "belirgin blok yapısını (pozitif kol ↔ negatif kol zıtlığı)\n"
         "korur; tümörde bu yapı büyük ölçüde kaybolur. CCD: 3,81 → 5,60.",
         ha="center", fontsize=6.8, color=METIN2)
kaydet(fig, "sekil6_korelasyon_matrisleri")

# ============================================================== SEKIL 7
# Baglanti kaybi: ilac genleri vs arka plan (ozgulluk kontrolu)
k = cup.dropna(subset=["d_baglanti_arkaplan"]).sort_values("d_baglanti_panel")
fig, ax = plt.subplots(figsize=(7.4, 4.0))
x = np.arange(len(k))
w = 0.36
ax.bar(x - w / 2, k["d_baglanti_panel"], width=w - 0.04, color=MAVI,
       label="Kemoterapi ilaç genleri", zorder=3)
ax.bar(x + w / 2, k["d_baglanti_arkaplan"], width=w - 0.04, color="#c9c9c9",
       label="Rastgele 500 gen (arka plan)", zorder=3)
ax.axhline(0, color=METIN2, linewidth=0.8)
ax.set_xticks(x)
ax.set_xticklabels(["%s\n%s" % (r.kohort, KANSER_KISA.get(r.kohort, r.kanser_tr))
                    for r in k.itertuples()], fontsize=6.8)
ax.tick_params(axis="x", length=0, pad=4)
ax.set_ylabel("Saat bağlantı gücündeki değişim\n(tümör − normal)")
ax.set_title("Şekil 7. Tümörde saat bağlantısının zayıflaması ilaç genlerine\n"
             "özgü değildir: transkriptom genelinde görülür")
ax.legend(loc="upper left")
sadelestir(ax)
ax.text(0.0, -0.37, "Tümör örnekleri, normal örnek sayısına eşitlenerek 50 kez "
        "alt-örneklendi (|ρ| küçük örneklemde yukarı yanlıdır).\n"
        "İlaç paneli ile arka plan arasındaki fark anlamlı değildir "
        "(eşleştirilmiş Wilcoxon p = 0,70) — negatif ama bilgilendirici bir sonuç.",
        transform=ax.transAxes, fontsize=6.8, color=METIN2)
kaydet(fig, "sekil7_baglanti_kaybi")

print("\nTamamlandi: %d sekil (PNG + PDF) -> figures/"
      % len([f for f in os.listdir(FIG) if f.endswith(".png")]))
