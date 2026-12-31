#!/usr/bin/env bash
# =====================================================================
#  TUBITAK Kronoterapi Projesi - tek komutluk calistirici
#
#  KULLANIM
#    ./calistir.sh            butun hatti bastan sona calistirir
#    ./calistir.sh 2          sadece 2. adimi calistirir
#    ./calistir.sh 2 5        2'den 5'e kadar olan adimlari calistirir
#    ./calistir.sh liste      adimlari listeler, hicbir sey calistirmaz
#    ./calistir.sh kurulum    sadece Python ortamini kurar
#    ./calistir.sh temizle    uretilen ciktilari siler (ham veri kalir)
#
#  OGRENME BETIKLERI (hesabi adim adim gosterir)
#    ./calistir.sh plan       calisma planini .docx olarak yeniden uretir
#
#    ./calistir.sh kosinor             Dbp / Liver icin kosinor regresyonu
#    ./calistir.sh kosinor Arntl Liver baska gen / doku
#    ./calistir.sh ccd                 LIHC icin CCD ve dCCD
#    ./calistir.sh ccd LUSC            baska kohort
#
#  Her adim, bir onceki adimin ciktisini gerektirir. Betik bunu kontrol
#  eder ve eksikse hangi adimi once calistirman gerektigini soyler.
# =====================================================================
set -u

KOK="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$KOK" || exit 1
VENV="$KOK/.venv"
PY="$VENV/bin/python"

# --- renkler (terminal destekliyorsa) --------------------------------
if [ -t 1 ]; then
  K=$'\033[31m'; Y=$'\033[32m'; S=$'\033[33m'; M=$'\033[36m'; N=$'\033[0m'; B=$'\033[1m'
else
  K=""; Y=""; S=""; M=""; N=""; B=""
fi

bilgi()  { printf "%s>>%s %s\n" "$M" "$N" "$1"; }
basari() { printf "%s[tamam]%s %s\n" "$Y" "$N" "$1"; }
uyari()  { printf "%s[uyari]%s %s\n" "$S" "$N" "$1"; }
hata()   { printf "%s[HATA]%s %s\n" "$K" "$N" "$1" >&2; }

# --- adim tanimlari ---------------------------------------------------
# numara | aciklama | komut | uretttigi dosya | gerektirdigi dosya
ADIM_AD=(
  "Veriyi indir (fare atlasi + TCGA, ~410 MB)"
  "Fare verisini hazirla"
  "Kosinor ritim analizi (226 bin test)"
  "Zamanlama pencereleri ve literatur karsilastirmasi"
  "TCGA: tumorde saat bozulmasi (CCD / dCCD)"
  "Saat-ilac geni baglanti gucu"
  "Butunlestirme"
  "Sekiller (7 adet, PNG + PDF)"
  "Paneli HGNC ve DGIdb ile dogrula (internet gerekir)"
  "Saglamlik: orneklem yanliligi, infiltrasyon, guc analizi"
  "V(t) negatif kontrolu (1000 sahte gen kumesi)"
  "Kronoterapi adayligi siralamasi"
  "Ikinci ritim yontemiyle capraz dogrulama (JTK benzeri)"
  "Insan faz verisi: tur cevirisinin sinanmasi (internet gerekir)"
  "Raporu TUBITAK bicimli .docx yap"
)
ADIM_KOMUT=(
  "bash code/00_download.sh"
  "$PY code/01_prepare_mouse.py"
  "$PY code/02_cosinor.py"
  "$PY code/03_timing_windows.py"
  "$PY code/04_tcga_ccd.py"
  "$PY code/05_coupling.py"
  "$PY code/06_integrate.py"
  "$PY code/07_figures.py"
  "$PY code/08_verify_panel.py"
  "$PY code/10_saglamlik.py"
  "$PY code/11_negatif_kontrol.py"
  "$PY code/12_ilac_siralamasi.py"
  "$PY code/13_jtk_capraz.py"
  "$PY code/14_insan_faz.py"
  "$PY code/09_make_docx.py"
)
ADIM_URETIR=(
  "data/raw/mouse_atlas"
  "results/mouse_expr_log2.tsv"
  "results/cosinor_all.tsv.gz"
  "results/C_zamanlama_penceresi.tsv"
  "results/D_ccd.tsv"
  "results/E_baglanti_kohort.tsv"
  "results/F_entegrasyon.tsv"
  "figures/sekil4_zamanlama_penceresi.png"
  "results/G_panel_dogrulama.tsv"
  "results/H_saglamlik.tsv"
  "results/I_negatif_kontrol.tsv"
  "results/J_ilac_siralamasi.tsv"
  "results/K_jtk_capraz.tsv"
  "results/L_insan_faz.tsv"
  "docs/PROJE_RAPORU.docx"
)
ADIM_GEREKIR=(
  ""
  "data/raw/mouse_atlas"
  "results/mouse_expr_log2.tsv"
  "results/cosinor_all.tsv.gz"
  "results/cosinor_all.tsv.gz"
  "results/D_ccd.tsv"
  "results/E_baglanti_kohort.tsv"
  "results/F_entegrasyon.tsv"
  "data/gene_panel.csv"
  "results/D_ccd.tsv"
  "results/C_zamanlama_penceresi.tsv"
  "results/I_negatif_kontrol.tsv"
  "results/A_zenginlesme.tsv"
  "results/cosinor_all.tsv.gz"
  "docs/PROJE_RAPORU.md"
)
N_ADIM=${#ADIM_AD[@]}

# --- ortam kurulumu ---------------------------------------------------
kurulum() {
  if [ ! -x "$PY" ]; then
    bilgi "Python ortami kuruluyor (.venv)..."
    python3 -m venv "$VENV" || { hata "venv kurulamadi. python3 yuklu mu?"; exit 1; }
  fi
  bilgi "Paketler kontrol ediliyor..."
  if ! "$PY" -c "import pandas, numpy, scipy, statsmodels, matplotlib, certifi, docx" 2>/dev/null; then
    bilgi "Eksik paketler kuruluyor (birkac dakika surebilir)..."
    "$VENV/bin/pip" install -q --upgrade pip
    "$VENV/bin/pip" install -q -r requirements.txt || { hata "Paket kurulumu basarisiz."; exit 1; }
  fi
  basari "Ortam hazir."
}

liste() {
  printf "\n%sADIMLAR%s\n\n" "$B" "$N"
  for ((i = 0; i < N_ADIM; i++)); do
    local u="${ADIM_URETIR[$i]}"
    if [ -e "$u" ]; then d="${Y}[var]${N}  "; else d="${S}[yok]${N}  "; fi
    printf "  %s%2d%s  %s%s\n" "$B" "$((i + 1))" "$N" "$d" "${ADIM_AD[$i]}"
  done
  printf "\n  %s[var]%s = cikti zaten uretilmis, tekrar calistirmaya gerek yok\n\n" "$Y" "$N"
}

temizle() {
  printf "Uretilen ciktilar silinecek (ham veri KALACAK):\n"
  printf "   results/*  figures/*  docs/PROJE_RAPORU.docx\n"
  read -r -p "Emin misin? [e/H] " c
  case "$c" in
    e | E)
      rm -rf results/* figures/* docs/PROJE_RAPORU.docx
      basari "Temizlendi. './calistir.sh 2' ile yeniden uretebilirsin."
      ;;
    *) bilgi "Vazgecildi, hicbir sey silinmedi." ;;
  esac
}

adim_calistir() {
  local i=$1
  local no=$((i + 1))
  local gerek="${ADIM_GEREKIR[$i]}"

  printf "\n%s===================================================================%s\n" "$B" "$N"
  printf "%sADIM %d/%d%s  %s\n" "$B" "$no" "$N_ADIM" "$N" "${ADIM_AD[$i]}"
  printf "%s===================================================================%s\n" "$B" "$N"

  if [ -n "$gerek" ] && [ ! -e "$gerek" ]; then
    hata "Bu adim '$gerek' dosyasini gerektiriyor ama o yok."
    for ((j = 0; j < N_ADIM; j++)); do
      if [ "${ADIM_URETIR[$j]}" = "$gerek" ]; then
        printf "       Once sunu calistir:  %s./calistir.sh %d%s\n" "$B" "$((j + 1))" "$N"
        return 1
      fi
    done
    printf "       Bu dosya projeyle birlikte gelmeliydi; eksikse depoyu kontrol et.\n"
    return 1
  fi

  local t0=$SECONDS
  if eval "${ADIM_KOMUT[$i]}"; then
    local sure=$((SECONDS - t0))
    if [ -e "${ADIM_URETIR[$i]}" ]; then
      basari "Adim $no bitti (${sure} sn) -> ${ADIM_URETIR[$i]}"
    else
      uyari "Adim $no hatasiz bitti ama beklenen cikti yok: ${ADIM_URETIR[$i]}"
    fi
    return 0
  else
    hata "Adim $no basarisiz oldu. Yukaridaki hata mesajini oku."
    [ "$no" = "9" ] && printf "       (Bu adim internet gerektirir.)\n"
    return 1
  fi
}

# --- ana akis ---------------------------------------------------------
case "${1:-}" in
  kosinor | kosinör | k)
    kurulum >/dev/null 2>&1 || { hata "Ortam kurulamadi."; exit 1; }
    shift
    if [ $# -eq 0 ]; then set -- Dbp Liver; fi
    if [ $# -eq 1 ]; then set -- "$1" Liver; fi
    exec "$PY" "$KOK/code/ogren_01_kosinor.py" "$@"
    ;;
  ccd | dccd | c)
    kurulum >/dev/null 2>&1 || { hata "Ortam kurulamadi."; exit 1; }
    shift
    if [ $# -eq 0 ]; then set -- LIHC; fi
    exec "$PY" "$KOK/code/ogren_02_ccd.py" "$@"
    ;;
  plan | p)
    kurulum >/dev/null 2>&1 || { hata "Ortam kurulamadi."; exit 1; }
    exec "$PY" "$KOK/code/16_plan_docx.py" "$KOK/CALISMA_PLANI.md"
    ;;
  liste | list | l) liste; exit 0 ;;
  kurulum | setup)  kurulum; exit 0 ;;
  temizle | clean)  temizle; exit 0 ;;
  yardim | -h | --help | help)
    sed -n '2,19p' "$0" | sed 's/^# \{0,1\}//'
    exit 0
    ;;
esac

bas=1
son=$N_ADIM
if [ $# -ge 1 ]; then
  if ! [[ "$1" =~ ^[0-9]+$ ]] || [ "$1" -lt 1 ] || [ "$1" -gt "$N_ADIM" ]; then
    hata "Gecersiz adim: '$1'. 1 ile $N_ADIM arasinda olmali."
    printf "       './calistir.sh liste' ile adimlari gorebilirsin.\n"
    exit 1
  fi
  bas=$1
  son=${2:-$1}
  if ! [[ "$son" =~ ^[0-9]+$ ]] || [ "$son" -lt "$bas" ] || [ "$son" -gt "$N_ADIM" ]; then
    hata "Gecersiz bitis adimi: '$son'."
    exit 1
  fi
fi

kurulum

printf "\n%sAdim %d'den %d'e calistirilacak.%s\n" "$B" "$bas" "$son" "$N"
T0=$SECONDS
for ((i = bas - 1; i < son; i++)); do
  adim_calistir "$i" || {
    printf "\n%sDurduruldu.%s Sorunu cozup su komutla devam edebilirsin:\n" "$K" "$N"
    printf "   %s./calistir.sh %d %d%s\n\n" "$B" "$((i + 1))" "$son" "$N"
    exit 1
  }
done

printf "\n%s===================================================================%s\n" "$Y" "$N"
printf "%sHEPSI TAMAM%s  (toplam %d dakika %d saniye)\n" "$B" "$N" $(((SECONDS - T0) / 60)) $(((SECONDS - T0) % 60))
printf "%s===================================================================%s\n\n" "$Y" "$N"
printf "  Rapor   : docs/PROJE_RAPORU.docx\n"
printf "  Sekiller: figures/\n"
printf "  Tablolar: results/\n\n"
printf "  Ogrenmek icin:\n"
printf "    ./.venv/bin/python code/ogren_01_kosinor.py Dbp Liver\n"
printf "    ./.venv/bin/python code/ogren_02_ccd.py LIHC\n\n"
