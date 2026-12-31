# -*- coding: utf-8 -*-
"""
Proje raporunu TUBITAK'in RESMI sablonuna dokerek .docx uretir.

09_make_docx.py raporu sifirdan kurar; bu betik ise sablon dosyasini
("proje_yazma_sablonu_2026-2027.docx") temel alir, icindeki kirmizi
aciklama metinlerini atar, basliklarini aynen korur ve altlarina bizim
metnimizi yerlestirir.

Sablondan ogrenilenler (docx'ten okunarak dogrulandi):
  * basliklar BUYUK HARF degil, Basligi Boyle, kalin, siyah, 12 punto
  * YZ beyaninin basligi "Yapay Zeka Araclari Kullanim Beyani:" (Zeka, iki nokta)
  * bolum sirasi: Ana Alan / Tematik / Ad -> YZ beyani -> Ozet ->
    Anahtar Kelimeler -> Amac -> Giris -> Yontem -> Is-Zaman -> Bulgular ->
    Sonuc ve Tartisma -> Oneriler -> Kaynaklar -> Ekler
  * is-zaman tablosu AY sutunlu (Isin Adi + NISAN..OCAK), hafta degil
  * "Kirmizi ile yazili kisimlar bilgi amaclidir ... silmeniz gerekmektedir"

Kullanim:  ./.venv/bin/python code/18_sablon_docx.py
"""

import importlib.util
import os
import re
import sys

from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml.ns import qn

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SABLON = os.path.expanduser(
    "~/Downloads/proje_yazma_sablonu_2026-2027.docx")
GIRDI = os.path.join(KOK, "docs", "PROJE_RAPORU.md")
CIKTI = os.path.join(KOK, "docs", "PROJE_RAPORU_SABLON.docx")

# 09_make_docx.py'yi modul olarak yukle (dosya adi rakamla basladigi icin
# dogrudan import edilemez); bicimleme yardimcilarini oradan aliyoruz ki
# iki cikti arasinda fark olmasin.
_spec = importlib.util.spec_from_file_location(
    "gen09", os.path.join(KOK, "code", "09_make_docx.py"))
gen09 = importlib.util.module_from_spec(_spec)
sys.modules["gen09"] = gen09
_spec.loader.exec_module(gen09)

YAZI = gen09.YAZI
PUNTO = gen09.PUNTO

# --- bizim BUYUK HARF basliklarimiz -> sablonun yazdigi bicim ------------
BASLIK_ESLEME = {
    "YAPAY ZEKÂ ARAÇLARI KULLANIM BEYANI":
        "Yapay Zeka Araçları Kullanım Beyanı:",
    "ÖZET": "Özet",
    "AMAÇ": "Amaç",
    "GİRİŞ": "Giriş",
    "YÖNTEM": "Yöntem",
    "PROJE İŞ-ZAMAN ÇİZELGESİ": "Proje İş-Zaman Çizelgesi",
    "BULGULAR": "Bulgular",
    "SONUÇ VE TARTIŞMA": "Sonuç ve Tartışma",
    "ÖNERİLER": "Öneriler",
    "KAYNAKLAR": "Kaynaklar",
    "EKLER": "Ekler",
}

# --- sablonun ay sutunlu is-zaman tablosu --------------------------------
# DIKKAT: aylar ogrencinin GERCEK calisma takvimine gore isaretlenmelidir.
# Asagidaki yerlesim, YZ beyanindaki "Aralik 2026" tarihi ve 4 Ocak 2027
# son basvuru tarihi esas alinarak Eylul-Ocak araligina yayilmistir.
AYLAR = ["NİSAN", "MAYIS", "HAZİRAN", "TEMMUZ", "AĞUSTOS",
         "EYLÜL", "EKİM", "KASIM", "ARALIK", "OCAK"]

IS_PAKETLERI = [
    ("Literatür taraması, araştırma sorusunun belirlenmesi", ["EYLÜL", "EKİM"]),
    ("İlaç–gen panelinin derlenmesi",                        ["EKİM"]),
    ("Panelin HGNC ve DGIdb ile doğrulanması",               ["EKİM", "KASIM"]),
    ("Veri kaynaklarının indirilmesi ve hazırlanması",       ["KASIM"]),
    ("Kosinör ritim analizi ve zenginleşme testi",           ["KASIM"]),
    ("Hassasiyet skoru ve zamanlama penceresi",              ["KASIM", "ARALIK"]),
    ("TCGA analizi (CCD, ΔCCD, bağlantı gücü)",              ["ARALIK"]),
    ("Sağlamlık kontrolleri ve şekillerin üretilmesi",        ["ARALIK"]),
    ("Proje raporu ve poster yazımı",                        ["ARALIK", "OCAK"]),
]


def govdeyi_bosalt(belge):
    """Sablonun metnini siler, sayfa ayarlarini (sectPr) korur."""
    govde = belge.element.body
    sectPr = govde.find(qn("w:sectPr"))
    for cocuk in list(govde):
        if cocuk is not sectPr:
            govde.remove(cocuk)


def sayfa_ayari(belge):
    """Sablon metni: 'her yanindan 2,5 cm bosluk, tek satir araligi,
    iki yana yasli, Times New Roman 12 punto'."""
    for b in belge.sections:
        b.top_margin = b.bottom_margin = Cm(2.5)
        b.left_margin = b.right_margin = Cm(2.5)
    n = belge.styles["Normal"]
    n.font.name = YAZI
    n.font.size = Pt(PUNTO)
    # Sablon dosyasinda bunlar tanimsiz birakilmis; Word'un kendi
    # varsayilanlari (1,08 satir araligi, 8 punto bosluk) devreye girip
    # belgeyi sisiriyor. Sablon METNI "tek satir araligi ile iki yana
    # yasli" dedigi icin acikca ayarliyoruz.
    pf = n.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.alignment = gen09.WD_ALIGN_PARAGRAPH.JUSTIFY
    rpr = n.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = rpr.makeelement(qn("w:rFonts"), {})
        rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs"):
        rf.set(qn(a), YAZI)


def sablon_basligi(belge, metin):
    """Sablondaki gibi: kalin, siyah, 12 punto, Basligi Boyle."""
    p = belge.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(12)
    pf.space_after = Pt(6)
    pf.keep_with_next = True
    r = p.add_run(metin)
    r.bold = True
    r.font.name = YAZI
    r.font.size = Pt(PUNTO)
    r.font.color.rgb = RGBColor(0, 0, 0)   # sablonda basliklar siyah
    return p


def is_zaman_tablosu(belge):
    """Sablonun ay sutunlu çizelgesini kurar."""
    t = belge.add_table(rows=2, cols=1 + len(AYLAR))
    t.style = "Table Grid"

    # 1. satir: "İşin Adı" + birlesik "AYLAR"
    ust = t.rows[0].cells
    ust[0].text = ""
    p = ust[0].paragraphs[0]
    r = p.add_run("İşin Adı"); r.bold = True; r.font.size = Pt(PUNTO - 3)
    birlesik = ust[1]
    for h in ust[2:]:
        birlesik = birlesik.merge(h)
    birlesik.text = ""
    p = birlesik.paragraphs[0]
    r = p.add_run("AYLAR"); r.bold = True; r.font.size = Pt(PUNTO - 3)

    # 2. satir: bos + ay adlari
    alt = t.rows[1].cells
    alt[0].text = ""
    for i, ay in enumerate(AYLAR):
        alt[i + 1].text = ""
        p = alt[i + 1].paragraphs[0]
        r = p.add_run(ay); r.bold = True; r.font.size = Pt(PUNTO - 4.5)

    # govde
    for ad, aylar in IS_PAKETLERI:
        h = t.add_row().cells
        h[0].text = ""
        p = h[0].paragraphs[0]
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(ad); r.font.size = Pt(PUNTO - 3)
        for i, ay in enumerate(AYLAR):
            h[i + 1].text = ""
            p = h[i + 1].paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            if ay in aylar:
                r = p.add_run("X"); r.bold = True; r.font.size = Pt(PUNTO - 3)

    # sutun genislikleri: ad 5,2 cm, aylar esit paylasir
    t.autofit = False
    for sat in t.rows:
        sat.cells[0].width = Cm(5.2)
        for h in sat.cells[1:]:
            h.width = Cm(1.08)
    belge.add_paragraph()
    return t


def on_isle(ham):
    """Markdown'i sablona uygun hale getirir:
      * BUYUK HARF bolum basliklarini sablonun yazdigi bicime cevirir
      * is-zaman markdown tablosunu [[ISZAMAN]] isaretiyle degistirir
        (yerine ay sutunlu sablon tablosu kurulacak)
    """
    cikti = []
    i = 0
    iszaman_bolumunde = False
    while i < len(ham):
        s = ham[i]
        d = s.strip()

        m = re.match(r"^##\s+(.*)$", d)
        if m:
            ad = m.group(1).strip()
            iszaman_bolumunde = (ad == "PROJE İŞ-ZAMAN ÇİZELGESİ")
            cikti.append("## " + BASLIK_ESLEME.get(ad, ad))
            i += 1
            continue

        # is-zaman bolumundeki markdown tablosunu at, isaret birak
        if (iszaman_bolumunde and d.startswith("|")
                and i + 1 < len(ham)
                and re.fullmatch(r"\|[\s:|-]+\|", ham[i + 1].strip())):
            while i < len(ham) and ham[i].strip().startswith("|"):
                i += 1
            cikti.append("[[ISZAMAN]]")
            continue

        cikti.append(s)
        i += 1
    return cikti


def main():
    if not os.path.exists(SABLON):
        sys.exit("Sablon bulunamadi: %s" % SABLON)

    ham = on_isle(open(GIRDI, encoding="utf-8").read().split("\n"))

    belge = Document(SABLON)          # sablonun stilleri/sayfa ayari miras alinir
    govdeyi_bosalt(belge)             # kirmizi aciklama metinleri gider
    sayfa_ayari(belge)

    yerlesen = set()
    i = 0
    while i < len(ham):
        s = ham[i]
        d = s.strip()

        if not d:
            i += 1
            continue

        # --- ay sutunlu is-zaman tablosu
        if d == "[[ISZAMAN]]":
            is_zaman_tablosu(belge)
            i += 1
            continue

        # --- ogrencinin elle dolduracagi ayrilmis alan
        m = re.fullmatch(r"\[\[BOSLUK:(\d+)\]\]", d)
        if m:
            for _ in range(int(m.group(1))):
                bp = belge.add_paragraph()
                bp.paragraph_format.space_before = Pt(0)
                bp.paragraph_format.space_after = Pt(0)
                bp.add_run("").font.size = Pt(PUNTO)
            i += 1
            continue

        if re.fullmatch(r"-{3,}", d):
            belge.add_paragraph().paragraph_format.space_after = Pt(2)
            i += 1
            continue

        # --- markdown tablosu
        if d.startswith("|") and i + 1 < len(ham) and \
                re.fullmatch(r"\|[\s:|-]+\|", ham[i + 1].strip()):
            blok = []
            while i < len(ham) and ham[i].strip().startswith("|"):
                blok.append(ham[i])
                i += 1
            gen09.tablo_ekle(belge, blok)
            continue

        # --- baslik
        m = re.match(r"(#{1,6})\s+(.*)", d)
        if m:
            duzey = len(m.group(1))
            ad = m.group(2).strip()
            if duzey <= 2:
                sablon_basligi(belge, ad)
            else:
                gen09.baslik(belge, ad, duzey)
            i += 1
            continue

        # --- alinti blogu
        if d.startswith(">"):
            parcalar = []
            while i < len(ham) and ham[i].strip().startswith(">"):
                parcalar.append(ham[i].strip().lstrip(">").strip())
                i += 1
            p = belge.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = pf.right_indent = Cm(0.8)
            pf.space_before = Pt(6); pf.space_after = Pt(8)
            gen09.satirici(p, " ".join(x for x in parcalar if x))
            for r in p.runs:
                r.font.color.rgb = gen09.GRI
            continue

        # --- liste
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
            # Sablonda "List Number"/"List Bullet" stilleri YOK; liste
            # isaretini elle yaziyoruz (asili girinti ile ayni gorunum).
            p = belge.add_paragraph()
            pf = p.paragraph_format
            pf.alignment = gen09.WD_ALIGN_PARAGRAPH.JUSTIFY
            pf.space_after = Pt(3)
            pf.left_indent = Cm(1.4)
            pf.first_line_indent = Cm(-0.6)
            isaret = ("%s. " % m.group(1)) if sirali else "\u2022  "
            p.add_run(isaret).font.size = Pt(PUNTO)
            gen09.satirici(p, govde)
            continue

        # --- duz paragraf (sekil yerlestirmesiyle birlikte)
        govde = d
        i += 1
        while (i < len(ham) and ham[i].strip()
               and not ham[i].strip().startswith(("|", "#", ">", "-", "*"))
               and not re.match(r"\s*\d+\.\s", ham[i])
               and not re.fullmatch(r"\[\[\w+:?\d*\]\]", ham[i].strip())):
            govde += " " + ham[i].strip()
            i += 1

        p = belge.add_paragraph()
        pf = p.paragraph_format
        pf.alignment = gen09.WD_ALIGN_PARAGRAPH.JUSTIFY
        pf.space_after = Pt(6)
        gen09.satirici(p, govde)

        # Bu paragrafta ilk kez anilan sekilleri hemen ardina yerlestir
        for no in sorted(set(int(x) for x in
                             re.findall(r"Şekil (\d)", govde))):
            if no in gen09.SEKIL_HARITASI and no not in yerlesen:
                if gen09.sekil_ekle(belge, no):
                    yerlesen.add(no)

    # Metinde anilmayan sekil kalmissa sona eklenir
    for no in sorted(gen09.SEKIL_HARITASI):
        if no not in yerlesen:
            print("  [not] Şekil %d metinde anilmadi, sona eklendi" % no)
            if gen09.sekil_ekle(belge, no):
                yerlesen.add(no)

    belge.save(CIKTI)
    print("[kaydedildi] %s" % os.path.relpath(CIKTI, KOK))
    print("  temel alinan sablon : %s" % os.path.basename(SABLON))
    print("  paragraf / tablo    : %d / %d"
          % (len(belge.paragraphs), len(belge.tables)))
    print("  gomulu sekil        : %d / %d"
          % (len(yerlesen), len(gen09.SEKIL_HARITASI)))


if __name__ == "__main__":
    main()
