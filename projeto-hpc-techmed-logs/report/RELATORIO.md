# Relatório – Projeto HPC (Anomalias em Séries Temporais)

## 1. Problema e relevância
Logs de ventiladores/pumps contêm sinais vitais de operação. Detecção rápida de anomalias ajuda a antecipar falhas e garantir segurança do paciente.

## 2. Arquitetura e paralelismo
- MPI (mpi4py) para distribuir arquivos entre processos
- Separação de I/O e computação (~`detect_anomalies`)
- Sumários por arquivo/rank, redução de métricas e agregação de anomalias

## 3. Dados e I/O
- Gerador sintético (`src/generate_data.py`) compatível com CSV (timestamp, device_id, value)
- Leitura vetorizada com pandas; futura migração p/ Parquet

## 4. Metodologia de experimentos
- Escalabilidade forte: `-np ∈ {1,2,4,8,16}`; massa de dados fixa (≥ 1M linhas)
- Parâmetros: `z ∈ {2.5,3.0,3.5}`, `roll ∈ {120,300,600}`
- Métricas: wall‑time, throughput, speedup, % de anomalias

## 5. Resultados
- Tabelas (CSV) em `results/summary.csv`, `results/bench.csv`
- Gráficos (opcional) – throughput vs. `-np`

## 6. Limitações e próximos passos
- Modelo simples (z-score/rolling); ruído real pode exigir STL/ARIMA/Prophet
- Balanceamento estático de carga; explorar `work-stealing`
- I/O CSV é gargalo; avaliar Parquet + compressão

## 7. Reprodutibilidade
- `scripts/build.sh`, `scripts/run_local.sh`, `scripts/job_cpu.slurm`
- Sem dependência de internet para dados (gerador sintético)
