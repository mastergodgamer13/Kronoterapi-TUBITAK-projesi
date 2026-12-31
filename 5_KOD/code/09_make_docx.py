#!/usr/bin/env python3
"""
09 - Proje raporunu TUBITAK bicim kurallarina uygun .docx olarak uretir.

TUBITAK 2204-A rapor sablonunun bicim kurallari:
  - Yazi tipi      : Times New Roman, 12 punto
  - Satir araligi  : tek
  - Kenar bosluklar: her yandan 2,5 cm
  - Hizalama       : iki yana yasli
  - Sayfa sinirir  : 20 sayfa

Girdi : docs/PROJE_RAPORU.md
Cikti : docs/PROJE_RAPORU.docx

Not: Markdown'in tamami degil, raporda kullanilan alt kumesi islenir
(basliklar, paragraflar, tablolar, siralanmis/siralanmamis listeler,
alinti bloklari, yatay cizgi ve satir ici *italik* / **kalin** / `kod`).
"""
import os
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Varsayilan: proje raporu. Argüman verilirse baska bir markdown dosyasi
# cevrilir (o zaman sekil gomulmez).
#     ./.venv/bin/python code/09_make_docx.py
#     ./.venv/bin/python code/09_make_docx.py BUGUNKU_PLAN.md
if len(sys.argv) > 1:
    GIRDI = os.path.abspath(sys.argv[1])
    CIKTI = os.path.splitext(GIRDI)[0] + ".docx"
    SEKIL_GOM = False
else:
    GIRDI = os.path.join(ROOT, "docs", "PROJE_RAPORU.md")
    CIKTI = os.path.join(ROOT, "docs", "PROJE_RAPORU.docx")
    SEKIL_GOM = True
SEKILLER = os.path.join(ROOT, "figures")

# Sekil numarasi -> (dosya adi, altyazi). Metinde "Sekil N" ilk gectigi
# paragrafin ardina yerlestirilir.
SEKIL_HARITASI = {
    1: ("sekil2_saat_faz_haritasi.png",
        "Şekil 1. Fare karaciğerinde çekirdek saat genlerinin akrofazları "
        "(yöntem doğrulaması)."),
    2: ("sekil1_zenginlesme.png",
        "Şekil 2. İlaç genlerinin ritimlilik zenginleşmesi (12 doku)."),
    3: ("sekil3_ornek_ritimler.png",
        "Şekil 3. Altı temsilci ilaç geninin ritmi ve kosinör uyumu."),
    4: ("sekil4_zamanlama_penceresi.png",
        "Şekil 4. Normal doku hassasiyet skoru V(t) ve güvenli pencere."),
    5: ("sekil5_dccd.png",
        "Şekil 5. On bir kanser türünde ΔCCD."),
    6: ("sekil7_baglanti_kaybi.png",
        "Şekil 6. Saat bağlantı değişimi: ilaç genleri ve arka plan."),
    # sekil6_korelasyon_matrisleri.png: Tablo 7 ve Sekil 5 ayni bilgiyi
    # sayisal olarak verdiginden 20 sayfa siniri icin EK BELGELER'e alindi.
}
GENISLIK_CM = 11.5   # varsayilan sekil genisligi (A4 metin alani 16,0 cm)

# Sekil basina genislik. Dik (portre) sekiller varsayilan genislikte sayfanin
# yarisindan fazlasini yer; 20 sayfa siniri icin daha dar basilirlar.
SEKIL_GENISLIK = {
    "sekil2_saat_faz_haritasi.png": 8.5,   # dik: 13,5 cm'de 16 cm yukseklik
}

YAZI = "Times New Roman"
PUNTO = 12
GRI = RGBColor(0x44, 0x44, 0x44)


# --------------------------------------------------------------- yardimcilar
def bicimle(belge):
    """Normal stili ve sayfa duzenini TUBITAK kurallarina ayarlar."""
    st = belge.styles["Normal"]
    st.font.name = YAZI
    st.font.size = Pt(PUNTO)
    # Turkce/Latin disi karakterler icin de ayni yazi tipi
    st.element.rPr.rFonts.set(qn("w:eastAsia"), YAZI)
    pf = st.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for b in belge.sections:
        b.top_margin = b.bottom_margin = Cm(2.5)
        b.left_margin = b.right_margin = Cm(2.5)


def satirici(p, metin):
    """**kalin**, *italik* ve `kod` isaretlemelerini calistirmalara cevirir."""
    for parca in re.split(r"(\*\*.+?\*\*|\*[^*\n]+?\*|`[^`\n]+?`)", metin):
        if not parca:
            continue
        if parca.startswith("**") and parca.endswith("**"):
            r = p.add_run(parca[2:-2]); r.bold = True
        elif parca.startswith("*") and parca.endswith("*"):
            r = p.add_run(parca[1:-1]); r.italic = True
        elif parca.startswith("`") and parca.endswith("`"):
            r = p.add_run(parca[1:-1]); r.font.name = "Courier New"
            r.font.size = Pt(PUNTO - 1.5)
        else:
            p.add_run(parca)


def baslik(belge, metin, duzey):
    p = belge.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(14 if duzey <= 2 else 10)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(metin)
    r.bold = True
    r.font.name = YAZI
    r.font.size = Pt({1: 14, 2: 13, 3: 12}.get(duzey, 12))
    return p


def tablo_ekle(belge, satirlar):
    """Markdown tablosunu (basliksatiri, ayirici, govde) Word tablosuna cevirir."""
    def hucreler(s):
        return [h.strip() for h in s.strip().strip("|").split("|")]

    bas = hucreler(satirlar[0])
    govde = [hucreler(s) for s in satirlar[2:] if s.strip()]
    t = belge.add_table(rows=1, cols=len(bas))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(bas):
        hc = t.rows[0].cells[i]
        hc.text = ""
        p = hc.paragraphs[0]
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(2)
        satirici(p, h)
        for r in p.runs:
            r.bold = True
            r.font.size = Pt(PUNTO - 2)
    for sat in govde:
        hc = t.add_row().cells
        for i, v in enumerate(sat[:len(bas)]):
            hc[i].text = ""
            p = hc[i].paragraphs[0]
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(2)
            satirici(p, v)
            for r in p.runs:
                r.font.size = Pt(PUNTO - 2)
    belge.add_paragraph()


def sekil_ekle(belge, no):
    """Verilen numarali sekli ve altyazisini belgeye ekler."""
    dosya, altyazi = SEKIL_HARITASI[no]
    yol = os.path.join(SEKILLER, dosya)
    if not os.path.exists(yol):
        print("  [uyari] sekil bulunamadi, atlandi: %s" % dosya)
        return False
    p = belge.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    g = SEKIL_GENISLIK.get(os.path.basename(yol), GENISLIK_CM)
    p.add_run().add_picture(yol, width=Cm(g))
    c = belge.add_paragraph()
    c.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(10)
    r = c.add_run(altyazi)
    r.font.size = Pt(PUNTO - 2)
    r.italic = True
    return True


# --------------------------------------------------------------------- ana
def main():
    ham = open(GIRDI, encoding="utf-8").read().split("\n")
    belge = Document()
    bicimle(belge)

    yerlesen = set()          # eklenmis sekil numaralari
    bekleyen = []             # bu paragraftan sonra eklenecekler

    i = 0
    while i < len(ham):
        s = ham[i]
        d = s.strip()

        # --- bos satir
        if not d:
            i += 1
            continue

        # --- [[BOSLUK:n]] : ogrencinin elle dolduracagi, ayrilmis yazim alani.
        # Markdown'da ust uste bos satirlar cokertildigi icin acik bir isaret
        # gerekiyor; n kadar bos paragraf uretir.
        m = re.fullmatch(r"\[\[BOSLUK:(\d+)\]\]", d)
        if m:
            for _ in range(int(m.group(1))):
                bp = belge.add_paragraph()
                bp.paragraph_format.space_before = Pt(0)
                bp.paragraph_format.space_after = Pt(0)
                bp.add_run("").font.size = Pt(PUNTO)
            i += 1
            continue

        # --- yatay cizgi
        if re.fullmatch(r"-{3,}", d):
            p = belge.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            i += 1
            continue

        # --- tablo
        if d.startswith("|") and i + 1 < len(ham) and \
                re.fullmatch(r"\|[\s:|-]+\|", ham[i + 1].strip()):
            blok = []
            while i < len(ham) and ham[i].strip().startswith("|"):
                blok.append(ham[i])
                i += 1
            tablo_ekle(belge, blok)
            continue

        # --- baslik
        m = re.match(r"(#{1,6})\s+(.*)", d)
        if m:
            baslik(belge, m.group(2).strip(), len(m.group(1)))
            i += 1
            continue

        # --- alinti blogu (uyari kutusu)
        if d.startswith(">"):
            parcalar = []
            while i < len(ham) and ham[i].strip().startswith(">"):
                parcalar.append(ham[i].strip().lstrip(">").strip())
                i += 1
            p = belge.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Cm(0.8)
            pf.right_indent = Cm(0.8)
            pf.space_before = Pt(6)
            pf.space_after = Pt(8)
            satirici(p, " ".join(x for x in parcalar if x))
            for r in p.runs:
                r.font.color.rgb = GRI
            i += 1 if not parcalar else 0
            continue

        # --- onay kutusu:  - [ ] veya - [x]
        mk = re.match(r"[-*]\s+\[([ xX])\]\s+(.*)", d)
        if mk:
            isaretli = mk.group(1).lower() == "x"
            govde = mk.group(2)
            i += 1
            while (i < len(ham) and ham[i].strip()
                   and ham[i].startswith(("   ", "\t"))
                   and not re.match(r"\s*([-*]|\d+\.)\s", ham[i])):
                govde += " " + ham[i].strip()
                i += 1
            p = belge.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Cm(0.8)
            pf.space_after = Pt(4)
            pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
            kutu = p.add_run(("\u2611  " if isaretli else "\u2610  "))
            kutu.font.size = Pt(PUNTO + 2)
            satirici(p, govde)
            continue

        # --- liste (siralanmis / siralanmamis), devam satirlariyla birlikte
        m = re.match(r"(\d+)\.\s+(.*)", d) or re.match(r"[-*]\s+(.*)", d)
        if m:
            sirali = bool(re.match(r"\d+\.\s", d))
            govde = m.group(2) if sirali else m.group(1)
            i += 1
            while (i < len(ham) and ham[i].strip()
                   and ham[i].startswith(("   ", "\t"))
                   and not re.match(r"\s*([-*]|\d+\.)\s", ham[i])):
                govde += " " + ham[i].strip()
                i += 1
            p = belge.add_paragraph(
                style="List Number" if sirali else "List Bullet")
            pf = p.paragraph_format
            pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            pf.space_after = Pt(3)
            pf.left_indent = Cm(0.8)
            satirici(p, govde)
            for r in p.runs:
                r.font.name = YAZI
                r.font.size = Pt(PUNTO)
            continue

        # --- normal paragraf (sarilmis satirlari birlestir)
        govde = d
        i += 1
        while (i < len(ham) and ham[i].strip()
               and not ham[i].strip().startswith(("#", "|", ">", "-", "*"))
               and not re.match(r"\s*\d+\.\s", ham[i])):
            govde += " " + ham[i].strip()
            i += 1
        p = belge.add_paragraph()
        satirici(p, govde)

        # Bu paragrafta ilk kez anilan sekilleri hemen ardina yerlestir
        if not SEKIL_GOM:
            continue
        for no in sorted(set(int(x) for x in
                             re.findall(r"Şekil (\d)", govde))):
            if no in SEKIL_HARITASI and no not in yerlesen:
                if sekil_ekle(belge, no):
                    yerlesen.add(no)

    # Metinde anilmayan sekiller kalmissa sona eklenir
    for no in (sorted(SEKIL_HARITASI) if SEKIL_GOM else []):
        if no not in yerlesen:
            print("  [not] Şekil %d metinde anilmadi, sona eklendi" % no)
            if sekil_ekle(belge, no):
                yerlesen.add(no)

    belge.save(CIKTI)

    # --- bilgi
    n_par = len(belge.paragraphs)
    n_tab = len(belge.tables)
    print("[kaydedildi] %s" % os.path.relpath(CIKTI, ROOT))
    print("  yazi tipi      : %s %d punto" % (YAZI, PUNTO))
    print("  kenar bosluk   : 2,5 cm (dort yan)")
    print("  satir araligi  : tek")
    print("  hizalama       : iki yana yasli")
    print("  paragraf / tablo: %d / %d" % (n_par, n_tab))
    if SEKIL_GOM:
        print("  gomulu sekil    : %d / %d" % (len(yerlesen), len(SEKIL_HARITASI)))
    if SEKIL_GOM:
        print("\nNot: Sayfa sayisi Word'de acildiginda kesinlesir; 20 sayfayi")
        print("asarsa once Ekler bolumundeki tablolar ayri dosyaya tasinmalidir.")


if __name__ == "__main__":
    main()
