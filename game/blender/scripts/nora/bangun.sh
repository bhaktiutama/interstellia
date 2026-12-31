# Bangun ulang Nora: bash bangun.sh FOLDER_KERJA PYTHON_DENGAN_BPY
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1; K=$1; P="$2 -E -s"; mkdir -p $K/k $K/aset $K/blend
$P kepala_nora.py $K/k > $K/kepala.log 2>&1
$P badan_nora.py $K/k > $K/badan.log 2>&1
$P rambut_nora.py $K/k > $K/rambut.log 2>&1
$P busana_nora.py $K/k kerja harian kencan > $K/busana.log 2>&1
$P rakit_nora.py $K/k $K/blend $K/aset > $K/rakit.log 2>&1
grep -h "Error\|Traceback" $K/*.log
