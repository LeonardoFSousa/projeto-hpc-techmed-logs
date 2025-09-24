#!/usr/bin/env bash
set -euo pipefail

if [ ! -d data_sample ] || [ -z "$(ls -A data_sample 2>/dev/null)" ]; then
  echo "[run_local] Gerando dados sintéticos..."
  python src/generate_data.py --devices 6 --files 4 --rows 100000
fi

mpirun -np 4 python src/main.py --input data_sample --pattern "*.csv" --z 3.0 --roll 300
