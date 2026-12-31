#!/usr/bin/env python3
"""
16 - Calisma planini, calisma sirasinda kullanilmak uzere tasarlanmis
     bir .docx kontrol listesine cevirir.

Bu betik 09_make_docx.py'den AYRIDIR ve kasten farkli bir bicim kullanir:
  09 -> TUBITAK rapor sablonu (Times New Roman 12, 2,5 cm, iki yana yasli)
  16 -> calisma dokumani (Calibri 11, 2 cm, sola yasli, renkli bantlar)

Bir kontrol listesi okunmak icin degil, masada acik durup uzerine
isaretlenmek icin vardir; bu yuzden tarama kolayligi one alinmistir.

Girdi : CALISMA_PLANI.md
Cikti : CALISMA_PLANI.docx
"""
import os
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GIRDI = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else \
    os.path.join(ROOT, "CALISMA_PLANI.md")
CIKTI = os.path.splitext(GIRDI)[0] + ".docx"

YAZI = "Calibri"
# Renkler: dogrulanmis veri gorsellestirme paletinden.
MAVI    = "257DE0"
TURUNCU = "F47230"
YESIL   = "00855F"
KOYU    = "191919"
GRI     = "5D5D5D"
# Acik dolgu tonlari (yazici dostu)
D_MAVI    = "EAF2FC"
D_TURUNCU = "FDF0E8"
D_YESIL   = "E8F6F1"
D_GRI     = "F2F3F5"


# --------------------------------------------------------------- yardimcilar
def devam_birlestir(satirlar, i, ilk):
    """Girintili devam satirlarini madde metnine katar.

    Bunsuz, satir sonunda bolunen **kalin** isaretleri ham gorunur ve
    devam satiri ayri bir paragraf olup girintisini kaybeder.
    """
    govde = [ilk]
    while i < len(satirlar):
        ham = satirlar[i]
        if not ham.strip() or not ham[:1].isspace():
            break
        if re.match(r"^\s*(- \[|[-*] |\d+\. |\||>|#|```)", ham):
            break
        govde.append(ham.strip())
        i += 1
    return " ".join(govde), i


def _alt(ust, ad, **nitelik):
    el = OxmlElement(ad)
    for k, v in nitelik.items():
        el.set(qn("w:" + k), v)
    ust.append(el)
    return el


def _pPr(p):
    """Paragraph nesnesi de, dogrudan XML ogesi de kabul eder."""
    if hasattr(p, "_p"):
        return p._p.get_or_add_pPr()
    if hasattr(p, "get_or_add_pPr"):
        return p.get_or_add_pPr()
    return p


def golge(p, renk):
    """Paragrafa ya da hucreye arka plan rengi verir."""
    _alt(_pPr(p), "w:shd", val="clear", color="auto", fill=renk)


def kenarlik(p, yon, renk, boyut="18"):
    pr = _pPr(p)
    bdr = pr.find(qn("w:pBdr"))
    if bdr is None:
        bdr = _alt(pr, "w:pBdr")
    _alt(bdr, "w:" + yon, val="single", sz=boyut, space="6", color=renk)


def bosluk(p, once=0, sonra=0):
    pf = p.paragraph_format
    pf.space_before = Pt(once)
    pf.space_after = Pt(sonra)
    pf.line_spacing = 1.08


PARCA = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")


def yaz(p, metin, boyut=11, kalin=False, italik=False, renk=None, yazi=None):
    """Satir ici **kalin**, *italik* ve `kod` isaretlerini isler.

    Ic ice gecmis olanlari da isler: **Neden `atan2` degil?** gibi.
    Duz bolme kullanilsaydi dis **...** butun parcayi yutar, icerideki
    ters tirnaklar metne oldugu gibi basilirdi.
    """
    for parca in PARCA.split(metin):
        if not parca:
            continue
        if parca.startswith("**") and parca.endswith("**") and len(parca) > 4:
            yaz(p, parca[2:-2], boyut, True, italik, renk, yazi)
            continue
        if parca.startswith("`") and parca.endswith("`") and len(parca) > 2:
            r = p.add_run(parca[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(boyut - 0.5)
            r.bold, r.italic = kalin, italik
            r.font.color.rgb = RGBColor.from_string(MAVI)
            continue
        if parca.startswith("*") and parca.endswith("*") and len(parca) > 2:
            yaz(p, parca[1:-1], boyut, kalin, True, renk, yazi)
            continue
        r = p.add_run(parca)
        r.font.name = yazi or YAZI
        r.font.size = Pt(boyut)
        r.bold, r.italic = kalin, italik
        if renk:
            r.font.color.rgb = RGBColor.from_string(renk)


def kutu(doc, metin, dolgu, kenar, etiket=None):
    p = doc.add_paragraph()
    bosluk(p, 8, 8)
    p.paragraph_format.left_indent = Cm(0.25)
    p.paragraph_format.right_indent = Cm(0.25)
    golge(p, dolgu)
    kenarlik(p, "left", kenar, "24")
    if etiket:
        r = p.add_run(etiket + "  ")
        r.font.name, r.font.size, r.bold = YAZI, Pt(9), True
        r.font.color.rgb = RGBColor.from_string(kenar)
    yaz(p, metin, 10.5)
    return p


def sayfa_numarasi(doc):
    p = doc.sections[0].footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    r.font.name, r.font.size = YAZI, Pt(9)
    r.font.color.rgb = RGBColor.from_string(GRI)
    for ad, nitelik in (("w:fldChar", {"w:fldCharType": "begin"}),
                        ("w:instrText", {"xml:space": "preserve"}),
                        ("w:fldChar", {"w:fldCharType": "end"})):
        el = OxmlElement(ad)
        for k, v in nitelik.items():
            el.set(qn(k), v)
        if ad == "w:instrText":
            el.text = " PAGE "
        r._r.append(el)


# --------------------------------------------------------------- tablo cizer
def _sutun_genislikleri(satirlar, toplam):
    """Sutun genisligini icerik uzunluguna gore paylastirir.

    Esit paylastirma, tek haneli bir '#' sutununa uzun bir aciklama
    sutunu kadar yer verir; bu da tabloyu okunmaz hale getirir.
    """
    n = len(satirlar[0])
    agirlik = []
    for xi in range(n):
        uzun = [len(re.sub(r"[*`]", "", s[xi])) for s in satirlar]
        # En uzun hucre degil, ust ceyrek: tek bir uzun hucre sutunu sismesin.
        uzun.sort()
        agirlik.append(max(4.0, uzun[int(len(uzun) * 0.75)] ** 0.75))
    pay = sum(agirlik)
    en_az = toplam * 0.08
    g = [max(en_az, toplam * a / pay) for a in agirlik]
    olcek = toplam / sum(g)
    return [x * olcek for x in g]


def tablo_ciz(doc, satirlar, hizalar, toplam=None):
    # Bos basliklı tablo (| | |) basliksiz cizilir; bos mavi bant birakmaz.
    baslikli = any(h.strip() for h in satirlar[0])
    if not baslikli:
        satirlar = satirlar[1:]
    t = doc.add_table(rows=len(satirlar), cols=len(satirlar[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.LEFT
    if toplam is not None:
        t.autofit = False
        _alt(t._tbl.tblPr, "w:tblLayout", type="fixed")
        genislikler = _sutun_genislikleri(satirlar, toplam)
        # Word tcW'yi okur, LibreOffice tblGrid'i: ikisini de yazmak gerekir.
        kilavuz = t._tbl.find(qn("w:tblGrid"))
        if kilavuz is not None:
            for sutun, g in zip(kilavuz.findall(qn("w:gridCol")), genislikler):
                sutun.set(qn("w:w"), str(int(g / 635)))   # EMU -> twip
    for yi, satir in enumerate(satirlar):
        for xi, hucre in enumerate(satir):
            c = t.cell(yi, xi)
            if toplam is not None:
                c.width = int(genislikler[xi])
            c.text = ""
            p = c.paragraphs[0]
            bosluk(p, 2, 2)
            if hizalar[xi] == "r":
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            elif hizalar[xi] == "c":
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if baslikli and yi == 0:
                golge(c._tc.get_or_add_tcPr(), MAVI)
                yaz(p, hucre, 9.5, kalin=True, renk="FFFFFF")
            else:
                if (yi if baslikli else yi + 1) % 2 == 0:
                    golge(c._tc.get_or_add_tcPr(), D_GRI)
                # Basliksiz tabloda ilk sutun etiket gibi davranir.
                yaz(p, hucre, 10, kalin=(not baslikli and xi == 0))
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return t


# --------------------------------------------------------------- ana cevirim
def main():
    if not os.path.exists(GIRDI):
        print("Girdi bulunamadi:", GIRDI)
        return 1

    doc = Document()
    s = doc.sections[0]
    s.top_margin = s.bottom_margin = Cm(2.0)
    s.left_margin = s.right_margin = Cm(2.0)
    genislik = s.page_width - s.left_margin - s.right_margin

    n = doc.styles["Normal"]
    n.font.name, n.font.size = YAZI, Pt(11)
    n.element.rPr.rFonts.set(qn("w:eastAsia"), YAZI)
    n.paragraph_format.space_after = Pt(6)
    n.paragraph_format.line_spacing = 1.08

    sayfa_numarasi(doc)

    satirlar = open(GIRDI, encoding="utf-8").read().split("\n")
    i, kutu_sayaci, onay_sayaci = 0, 0, 0

    while i < len(satirlar):
        ham = satirlar[i]
        sat = ham.strip()

        # --- bos satir / yatay cizgi: bantlar zaten ayiriyor
        if not sat or sat == "---":
            i += 1
            continue

        # --- kod blogu
        if sat.startswith("```"):
            i += 1
            kod = []
            while i < len(satirlar) and not satirlar[i].strip().startswith("```"):
                kod.append(satirlar[i])
                i += 1
            i += 1
            p = doc.add_paragraph()
            bosluk(p, 6, 8)
            p.paragraph_format.left_indent = Cm(0.4)
            golge(p, D_GRI)
            r = p.add_run("\n".join(kod))
            r.font.name, r.font.size = "Consolas", Pt(9.5)
            continue

        # --- baslik 1: kapak
        if sat.startswith("# "):
            p = doc.add_paragraph()
            bosluk(p, 0, 2)
            yaz(p, sat[2:], 22, kalin=True, renk=KOYU)
            kenarlik(p, "bottom", MAVI, "24")
            i += 1
            continue

        # --- baslik 2: renkli bant (blok basliklari)
        if sat.startswith("## "):
            # "BLOK 5 — ... · 120 dk · ⭐ EN DEGERLISI" gibi basliklarda
            # sureyi, son parca degil, suresi olan parca olarak ayikla.
            parcalar = sat[3:].split(" · ")
            sure = ""
            for xi, parca in enumerate(parcalar):
                if re.fullmatch(r"\s*\d+[.,]?\d*\s*(dk|sa|saat|dakika)\s*", parca):
                    sure = parcalar.pop(xi).strip()
                    break
            metin = " · ".join(parcalar)
            p = doc.add_paragraph()
            bosluk(p, 16, 6)
            p.paragraph_format.left_indent = Cm(0.2)
            p.paragraph_format.right_indent = Cm(0.2)
            golge(p, MAVI)
            p.paragraph_format.tab_stops.add_tab_stop(
                genislik - Cm(0.5), WD_TAB_ALIGNMENT.RIGHT)
            yaz(p, metin, 13, kalin=True, renk="FFFFFF")
            if sure:
                r = p.add_run("\t" + sure.replace("·", "").strip())
                r.font.name, r.font.size, r.bold = YAZI, Pt(10.5), True
                r.font.color.rgb = RGBColor.from_string("FFFFFF")
            i += 1
            continue

        # --- baslik 3
        if sat.startswith("### "):
            p = doc.add_paragraph()
            bosluk(p, 12, 4)
            yaz(p, sat[4:], 11.5, kalin=True, renk=MAVI)
            i += 1
            continue

        # --- tablo
        if sat.startswith("|"):
            blok = []
            while i < len(satirlar) and satirlar[i].strip().startswith("|"):
                blok.append(satirlar[i].strip())
                i += 1
            hucreler = [[h.strip() for h in b.strip("|").split("|")] for b in blok]
            hizalar = ["l"] * len(hucreler[0])
            if len(hucreler) > 1 and set(hucreler[1][0]) <= set("-: "):
                for xi, ay in enumerate(hucreler[1]):
                    if ay.strip().endswith(":") and ay.strip().startswith(":"):
                        hizalar[xi] = "c"
                    elif ay.strip().endswith(":"):
                        hizalar[xi] = "r"
                hucreler.pop(1)
            tablo_ciz(doc, hucreler, hizalar, genislik)
            continue

        # --- alinti: vurgu kutusu
        if sat.startswith("> "):
            blok = []
            while i < len(satirlar) and satirlar[i].strip().startswith(">"):
                blok.append(satirlar[i].strip().lstrip(">").strip())
                i += 1
            kutu(doc, " ".join(blok), D_MAVI, MAVI)
            kutu_sayaci += 1
            continue

        # --- onay kutusu
        m = re.match(r"^- \[([ xX])\] (.+)$", sat)
        if m:
            p = doc.add_paragraph()
            bosluk(p, 1, 1)
            p.paragraph_format.left_indent = Cm(0.9)
            p.paragraph_format.first_line_indent = Cm(-0.9)
            r = p.add_run("☒  " if m.group(1) != " " else "☐  ")
            r.font.name, r.font.size, r.bold = YAZI, Pt(13), True
            r.font.color.rgb = RGBColor.from_string(MAVI)
            metin, i = devam_birlestir(satirlar, i + 1, m.group(2))
            yaz(p, metin, 11)
            onay_sayaci += 1
            continue

        # --- madde / numarali liste
        m = re.match(r"^(\d+)\. (.+)$", sat)
        if sat.startswith("- ") or m:
            p = doc.add_paragraph()
            bosluk(p, 1, 1)
            p.paragraph_format.left_indent = Cm(0.9)
            p.paragraph_format.first_line_indent = Cm(-0.5)
            isaret = (m.group(1) + ".") if m else "•"
            r = p.add_run(isaret + "  ")
            r.font.name, r.font.size = YAZI, Pt(11)
            r.font.color.rgb = RGBColor.from_string(GRI)
            metin, i = devam_birlestir(
                satirlar, i + 1, m.group(2) if m else sat[2:])
            yaz(p, metin, 11)
            continue

        # --- ozel paragraflar: CIKTI / Uyari / Kural
        for anahtar, dolgu, kenar in (
                ("**ÇIKTI:**", D_YESIL, YESIL),
                ("**Uyarı:**", D_TURUNCU, TURUNCU),
                ("**Kural:**", D_TURUNCU, TURUNCU)):
            if sat.startswith(anahtar):
                govde = [sat[len(anahtar):].strip()]
                i += 1
                while i < len(satirlar) and satirlar[i].strip() and \
                        not re.match(r"^(#|\||-|>|\d+\.|```)", satirlar[i].strip()):
                    govde.append(satirlar[i].strip())
                    i += 1
                kutu(doc, " ".join(govde), dolgu, kenar,
                     anahtar.strip("*:").upper())
                kutu_sayaci += 1
                break
        else:
            # --- duz paragraf (devam satirlarini birlestir)
            govde = [sat]
            i += 1
            while i < len(satirlar) and satirlar[i].strip() and \
                    not re.match(r"^(#|\||-|>|\d+\.|```|\*\*ÇIKTI|\*\*Uyarı|\*\*Kural)",
                                 satirlar[i].strip()):
                govde.append(satirlar[i].strip())
                i += 1
            p = doc.add_paragraph()
            bosluk(p, 2, 6)
            yaz(p, " ".join(govde), 11)

    doc.save(CIKTI)
    print("kaydedildi :", CIKTI)
    print("onay kutusu:", onay_sayaci)
    print("vurgu kutu :", kutu_sayaci)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
