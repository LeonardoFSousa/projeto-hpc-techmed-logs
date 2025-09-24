#!/bin/bash
#SBATCH --job-name=proj_cpu
#SBATCH --output=results/%x_%j.out
#SBATCH --error=results/%x_%j.err
#SBATCH --time=00:20:00
#SBATCH --ntasks=16
#SBATCH --cpus-per-task=1
#SBATCH --mem=8G
# Ajuste a partição/fila conforme o SD: ex.:
# #SBATCH --partition=cpu

# Ambiente (exemplo; ajuste conforme módulos do SD)
# module load python/3.10 mpi/openmpi
# source $HOME/.venvs/proj/bin/activate

# (Opcional) gerar dados no /scratch
# srun python src/generate_data.py --out $SCRATCH/projeto-hpc-techmed-logs/data_sample --devices 8 --files 8 --rows 200000

srun python src/main.py --input data_sample --pattern "*.csv" --z 3.0 --roll 300 --out results
