#!/usr/bin/env bash
# A7 ÖLÇÜMÜ (25 Aralık 2026). Soru: 600 saniyelik sınır neyi kaybettiriyor,
# sınırı büyütmek kurtarır mı ve kaça mal olur?
#
# Ölçülen ligand: CMNPD15870 (VEGFR2 koşumunda sınırı aşan TEK ligand).
# Ayarlar aşama 4'ün kendi ayarları: exhaustiveness 16, num_modes 9,
# seed 42. Değişen tek şey --cpu ve sınır.
#
# KOŞUM: wsl -e bash olcumler/a7_zaman_asimi.sh
set -u
KOK="/mnt/c/Users/Arat/Documents/denizel-tarama"
cd "$KOK" || exit 1
VINA="./bin/vina"
REC="vegfr2/docking/receptor.pdbqt"
LIG="vegfr2/docking/ligands/CMNPD15870_6b5bffaa.pdbqt"
CIK="$KOK/olcumler/a7_cikti"
mkdir -p "$CIK"
KUTU="--center_x -24.622 --center_y -0.388 --center_z -10.929 \
      --size_x 25.89 --size_y 20.0 --size_z 23.35"

kos() {                       # $1 = ad, $2 = exhaustiveness, $3 = cpu
  local ad="$1" exh="$2" cpu="$3"
  local bas son sure skor
  bas=$(date +%s)
  $VINA --receptor "$REC" --ligand "$LIG" $KUTU \
        --exhaustiveness "$exh" --num_modes 9 --seed 42 --cpu "$cpu" \
        --out "$CIK/$ad.pdbqt" > "$CIK/$ad.log" 2>&1
  son=$(date +%s); sure=$((son - bas))
  skor=$(grep -m1 -E '^ *1 ' "$CIK/$ad.log" | awk '{print $2}')
  echo "$ad|exh=$exh|cpu=$cpu|sure_s=$sure|en_iyi_skor=${skor:-YOK}"
  echo "$ad|exh=$exh|cpu=$cpu|sure_s=$sure|en_iyi_skor=${skor:-YOK}" \
       >> "$CIK/sonuc.txt"
}

echo "A7 olcumu basladi: $(date -u +'%Y-%m-%d %H:%M UTC')" | tee "$CIK/sonuc.txt"
echo "makine: $(nproc) cekirdek, $(uname -r)" | tee -a "$CIK/sonuc.txt"
kos "kosumun_ayari_cpu1" 16 1     # aşama 4'ün birebir ayarı (sınırsız süre)
kos "cpu4" 16 4                   # tek ligand, dört çekirdek
kos "exh8_cpu1" 8 1               # yarı arama derinliği
echo "bitti: $(date -u +'%Y-%m-%d %H:%M UTC')" | tee -a "$CIK/sonuc.txt"
