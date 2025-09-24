# Projeto HPC — Anomalias em Séries Temporais (TechMed)

## Visão geral
Pipeline MPI (Python + mpi4py) que processa logs de equipamentos hospitalares (ventiladores/pumps), detecta anomalias por z‑score/estatísticas móveis, mede throughput e speedup, e prepara scripts SLURM para execução no Santos Dumont. Inclui gerador sintético para desenvolvimento local.

## Requisitos
- Python 3.10+
- mpi4py
- pandas, numpy, matplotlib (opcional para gráficos)
- SLURM (no cluster Santos Dumont)

Instalação local:
```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r env/requirements.txt
```

## Como rodar (local)
Gerar dados sintéticos (padrão: 4 arquivos x 100k linhas = 400k amostras):
```bash
python src/generate_data.py --devices 6 --files 4 --rows 100000
```
Executar pipeline MPI com 4 processos:
```bash
mpirun -np 4 python src/main.py   --input data_sample   --pattern "*.csv"   --z 3.0   --roll 300
```
Saídas principais em `results/`:
- `metrics.json` — tempos, throughput, speedup (se `profile.sh` usado)
- `anomalies.csv` — amostras marcadas como anomalia
- `summary.csv` — contagens por arquivo/dispositivo
- `plots/*.png` — gráficos (opcional)

## Como rodar (Santos Dumont)
1. Ajuste módulos/ambiente conforme disponibilidade do SD (Ex.: `module load python/3.10 mpi/openmpi`)
2. Instale dependências no ambiente do usuário (venv/conda)
3. Opcional: gere dados em `/scratch/$USER/projeto-hpc-techmed-logs/data_sample`
4. Submeta o job:
```bash
sbatch scripts/job_cpu.slurm
```
Acompanhe:
```bash
squeue -u $USER
sacct -j <jobid>
less -S results/proj_cpu_<jobid>.out
```

## Estrutura (árvore)
```
projeto-hpc-techmed-logs/
├─ README.md
├─ env/
│  └─ requirements.txt
├─ src/
│  ├─ main.py
│  ├─ generate_data.py
│  └─ utils.py
├─ data_sample/
│  └─ (gerado em tempo de execução)
├─ scripts/
│  ├─ build.sh
│  ├─ run_local.sh
│  ├─ job_cpu.slurm
│  ├─ job_gpu.slurm
│  └─ profile.sh
├─ results/
│  └─ (artefatos de execução)
└─ report/
   ├─ RELATORIO.md
   └─ (exporte para PDF quando finalizar)
```

## Experimentos sugeridos
- Escalabilidade forte: fixar total de dados e variar `-np` em {1,2,4,8,16}
- Sensibilidade de `--z` (2.5, 3.0, 3.5) e janela `--roll` (120, 300, 600)
- Tamanho de arquivo e número de arquivos por processo

## Resultados
- Tabelas e gráficos em `results/`
- Discutir **speedup**, **eficiência** e **bottlenecks** (I/O vs CPU vs comunicação)
