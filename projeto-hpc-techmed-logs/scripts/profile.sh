#!/usr/bin/env bash
set -euo pipefail

OUT=results
mkdir -p "$OUT"

rm -f "$OUT"/bench.csv

echo "procs,wall_time,throughput" >> "$OUT"/bench.csv

for P in 1 2 4 8 16; do
  echo "[profile] Rodando com $P processos..."
  T0=$(date +%s.%N)
  mpirun -np $P python src/main.py --input data_sample --pattern "*.csv" --z 3.0 --roll 300 --out $OUT > /dev/null
  T1=$(date +%s.%N)
  ELAPSED=$(python - <<PY
import sys
print(round(float(sys.argv[2]) - float(sys.argv[1]), 4))
PY
$T0 $T1)
  # Se jq não estiver disponível, use Python para ler metrics.json
  if command -v jq >/dev/null 2>&1; then
    THR=$(jq -r '.throughput_rows_per_sec' "$OUT/metrics.json")
  else
    THR=$(python - <<'PY'
import json,sys
print(json.load(open("results/metrics.json"))["throughput_rows_per_sec"])
PY
)
  fi
  echo "$P,$ELAPSED,$THR" >> "$OUT"/bench.csv
done

echo "Perfil final em $OUT/bench.csv"
