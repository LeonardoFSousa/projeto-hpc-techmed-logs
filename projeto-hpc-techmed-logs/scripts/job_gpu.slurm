#!/bin/bash
#SBATCH --job-name=proj_gpu
#SBATCH --output=results/%x_%j.out
#SBATCH --error=results/%x_%j.err
#SBATCH --time=00:30:00
#SBATCH --gpus=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
# #SBATCH --partition=gpu   # ajuste conforme fila de GPU no SD

# Exemplo para futura versão com CuPy/PyTorch
# module load cuda python/3.10
# srun python src/main_gpu.py

echo "Placeholder para execução GPU (não utilizado nesta versão)."
