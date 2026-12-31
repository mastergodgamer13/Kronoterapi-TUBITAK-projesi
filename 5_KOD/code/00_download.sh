#!/bin/bash
# Veri indirme - TUBITAK kronoterapi projesi
set -u
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT" || exit 1
mkdir -p data/raw/mouse_atlas data/raw/tcga

echo "### 0) Fare atlasi mikroarray matrisi (GSE54650) ve platform anotasyonu (GPL6246)"
indir() {
  if [ -s "$1" ]; then echo "  [var] $1"; return; fi
  curl -fsS -m 900 -o "$1" "$2" && echo "  [ok] $1" || echo "  [HATA] $1"
}
indir data/raw/mouse_atlas/GSE54650_series_matrix.txt.gz \
  "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE54nnn/GSE54650/matrix/GSE54650_series_matrix.txt.gz"
indir data/raw/mouse_atlas/GPL6246.annot.gz \
  "https://ftp.ncbi.nlm.nih.gov/geo/platforms/GPL6nnn/GPL6246/annot/GPL6246.annot.gz"

echo "### 1) Fare 12-organ sirkadiyen atlasi (GSE54651, Zhang et al. 2014 PNAS)"
BASE="https://ftp.ncbi.nlm.nih.gov/geo/series/GSE54nnn/GSE54651/suppl"
for T in Adr Aor BFat Bstm Cer Hrt Hyp Kid Liv Lun Mus WFat; do
  F="data/raw/mouse_atlas/GSE54651_${T}_quant.txt.gz"
  if [ -s "$F" ]; then echo "  [var] $T"; continue; fi
  curl -sS -m 600 -o "$F" "$BASE/GSE54651_${T}_quant.txt.gz" && echo "  [ok] $T $(du -h "$F" | cut -f1)" || echo "  [HATA] $T"
done

echo "### 2) TCGA tumor/normal ifade matrisleri (UCSC Xena)"
for C in BRCA LUAD LUSC LIHC KIRC KIRP THCA PRAD COAD STAD HNSC UCEC BLCA KICH CHOL ESCA; do
  F="data/raw/tcga/TCGA.${C}.HiSeqV2.gz"
  if [ -s "$F" ]; then echo "  [var] $C"; continue; fi
  curl -sSL -m 900 -o "$F" "https://tcga.xenahubs.net/download/TCGA.${C}.sampleMap/HiSeqV2.gz" \
    && echo "  [ok] $C $(du -h "$F" | cut -f1)" || echo "  [HATA] $C"
done
echo "### BITTI"
