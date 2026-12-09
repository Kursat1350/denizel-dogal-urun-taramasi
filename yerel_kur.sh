#!/usr/bin/env bash
# =====================================================================
#  YEREL / WSL2 KURULUM VE KOSUM  (GPU gerekmez)
#
#  Ne yapar:
#    1) Gereken sistem paketlerini kurar (sudo ister)
#    2) Proje icinde .venv olusturup Python paketlerini kurar
#    3) Pipeline'i GNINA'SIZ modda kosturur (AŞAMA 0 -> 7)
#
#  Kullanim:
#    bash yerel_kur.sh              # kurulum + tam kosum
#    bash yerel_kur.sh --smoke      # once hizli duman testi (ONERILIR)
#    bash yerel_kur.sh --sadece-kur # yalnizca kurulum, kosum yok
#    bash yerel_kur.sh --hedef vegfr2    # baska bir reseptor
#
#  Hedef listesi : python src/hedefler.py   (ayrinti: HEDEFLER.md)
#  WSL2 rehberi  : WSL_KURULUM.md
# =====================================================================
set -euo pipefail

KOK="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$KOK"

# Veri ve ara dosyalar kodun yanina yazilir (Colab'daki duzenle ayni).
export GBM_ROOT="$KOK"
# GNINA'siz mod: 1.9 GB binary indirilmez, CNN yeniden skorlama yapilmaz.
# PLIP etkilesim analizi (salt CPU) KOSAR.
export GBM_GNINA=0

SMOKE=""
SADECE_KUR=0
HEDEF=""
bekle_deger=0
for a in "$@"; do
  if [[ "$bekle_deger" == "1" ]]; then
    HEDEF="$a"; bekle_deger=0; continue
  fi
  case "$a" in
    --smoke) SMOKE="--smoke" ;;
    --sadece-kur) SADECE_KUR=1 ;;
    --hedef) bekle_deger=1 ;;
    --hedef=*) HEDEF="${a#--hedef=}" ;;
    *) echo "bilinmeyen secenek: $a"; exit 2 ;;
  esac
done
if [[ "$bekle_deger" == "1" ]]; then
  echo "--hedef bir deger bekliyor (ornek: --hedef vegfr2)"; exit 2
fi
# Hedef HEM ortam degiskeni HEM bayrak olarak veriliyor: biri eksik kalirsa
# asamalar sessizce baska bir proteine calisir. Bayrak verilmediginde
# GBM_HEDEF de kurulmuyor; o zaman config varsayilan hedefe (EGFR) duser.
# Bos dizi yerine bos DIZGI kullaniliyor: `set -u` altinda bos bir dizinin
# "${dizi[@]}" ile genislemesi eski bash surumlerinde hata veriyor.
HEDEF_BAYRAK=""
if [[ -n "$HEDEF" ]]; then
  export GBM_HEDEF="$HEDEF"
  if [[ "$HEDEF" == *" "* ]]; then
    # Bosluklu bir .json yolu tirnaksiz genislerse iki ayri bayraga
    # bolunur; bu durumda yalnizca ortam degiskenine guveniyoruz.
    echo "    (hedef yolunda bosluk var -> yalnizca GBM_HEDEF ile geciriliyor)"
  else
    HEDEF_BAYRAK="--hedef $HEDEF"
  fi
fi

echo "======================================================================"
echo "  DENIZEL DOGAL URUN TARAMASI — YEREL KOSUM"
echo "  kok      : $KOK"
echo "  hedef    : ${HEDEF:-egfr (varsayilan)}"
echo "  mod      : GNINA'SIZ (GPU gerekmez)"
echo "======================================================================"

if [[ "$(uname -s)" == MINGW* || "$(uname -s)" == CYGWIN* ]]; then
  echo "!! Bu betik Git Bash/MSYS icinde DEGIL, WSL2 (Ubuntu) icinde kosmali."
  echo "   Rehber: WSL_KURULUM.md"
  exit 1
fi

# --- 1) Sistem paketleri --------------------------------------------
# Vina binary'si ve rdkit/plip tekerlekleri bunlara dinamik bagli.
echo
echo ">>> 1/3  Sistem paketleri (sudo sifresi istenebilir)"
SISTEM=(python3-venv python3-pip python3-dev build-essential
        libboost-all-dev libopenblas-dev libgomp1 libxrender1 libxext6 wget)
if command -v apt-get >/dev/null 2>&1; then
  sudo apt-get update -qq
  sudo apt-get install -y -qq "${SISTEM[@]}"
else
  echo "    (apt-get yok — paketleri elle kurman gerekebilir: ${SISTEM[*]})"
fi

# --- 2) Sanal ortam -------------------------------------------------
echo
echo ">>> 2/3  Python sanal ortami (.venv)"
if [[ ! -d .venv ]]; then
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --upgrade pip --quiet

PY="$KOK/.venv/bin/python"
echo "    python : $($PY --version)"

# --- 3) Kosum -------------------------------------------------------
echo
echo ">>> 3/3  Kurulum dogrulamasi ve pipeline"
if [[ "$SADECE_KUR" == "1" ]]; then
  # shellcheck disable=SC2086  (bayragin bolunmesi ISTENIYOR)
  "$PY" src/00_setup.py --install-deps --gnina-yok $HEDEF_BAYRAK
  echo
  echo "Kurulum bitti. CMNPD dosyasini $KOK/input/ icine koy, sonra:"
  echo "  source .venv/bin/activate"
  echo "  python src/run_all.py --from 0 --gnina-yok --smoke   # once duman testi"
  echo "  python src/run_all.py --from 0 --gnina-yok           # tam kosum"
  exit 0
fi

# AŞAMA 0 pip kurulumunu da yapar; ayri cagiriyoruz cunku paketler
# kurulduktan sonra ayni surecte gorunmeyebiliyor (yeni surec gerekir).
# shellcheck disable=SC2086
"$PY" src/00_setup.py --install-deps --gnina-yok $HEDEF_BAYRAK || {
  echo
  echo "!! AŞAMA 0 eksik bildirdi. Yukaridaki [DIKKAT] satirlarini oku."
  echo "   Cogu zaman tek eksik CMNPD girdi dosyasidir: $KOK/input/"
  exit 1
}

echo
echo ">>> Pipeline basliyor (AŞAMA 1 -> 7)"
if [[ -n "$SMOKE" ]]; then
  echo "    DUMAN TESTI: az molekul, az epoch — sadece akis kontrolu"
else
  echo "    DIKKAT: AŞAMA 4 (docking) bu makinede saatler surebilir."
  echo "    Durdurursan poz onbellegi sayesinde kaldigi yerden devam eder:"
  echo "      python src/run_all.py --from 4 --gnina-yok"
fi
# shellcheck disable=SC2086
"$PY" src/run_all.py --from 1 --gnina-yok $SMOKE $HEDEF_BAYRAK

echo
echo "======================================================================"
echo "  BITTI. Yayina hazir statik site:"
# Cikti klasoru hedefe gore degisiyor; yolu config'in kendisine sorduk ki
# burada yazan yol ile gercekten yazilan yer AYNI olsun.
SITE_YOLU="$("$PY" -c 'import sys; sys.path.insert(0, "src"); import config; print(config.SITE_DIR / "index.html")' || echo "$KOK/<hedef>/site/index.html")"
echo "    $SITE_YOLU"
echo "======================================================================"
