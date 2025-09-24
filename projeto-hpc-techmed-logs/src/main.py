from __future__ import annotations
import argparse, time, json
from pathlib import Path
from glob import glob
import numpy as np
import pandas as pd
from mpi4py import MPI
from utils import ensure_dir, save_json

comm = MPI.COMM_WORLD
RANK = comm.Get_rank()
SIZE = comm.Get_size()

def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="data_sample", help="pasta com CSVs")
    ap.add_argument("--pattern", default="*.csv")
    ap.add_argument("--z", type=float, default=3.0, help="limiar z-score")
    ap.add_argument("--roll", type=int, default=300, help="janela rolling para média/desvio")
    ap.add_argument("--out", default="results")
    return ap.parse_args()

def split_work(items):
    n = len(items)
    if n == 0:
        return []
    chunk = (n + SIZE - 1) // SIZE
    start = RANK * chunk
    end = min(n, start + chunk)
    return items[start:end]

def detect_anomalies(df: pd.DataFrame, z=3.0, roll=300) -> pd.DataFrame:
    df = df.sort_values(["device_id", "timestamp"]).reset_index(drop=True)
    df["roll_mean"] = (
        df.groupby("device_id")["value"].transform(lambda s: s.rolling(roll, min_periods=roll//3).mean())
    )
    df["roll_std"] = (
        df.groupby("device_id")["value"].transform(lambda s: s.rolling(roll, min_periods=roll//3).std(ddof=0))
    )
    df["zscore"] = (df["value"] - df["roll_mean"]) / (df["roll_std"] + 1e-9)
    df["is_anomaly"] = df["zscore"].abs() >= z
    return df

def main():
    args = parse_args()
    t0 = time.perf_counter()

    if RANK == 0:
        files = sorted(glob(str(Path(args.input) / args.pattern)))
    else:
        files = None
    files = comm.bcast(files, root=0)

    my_files = split_work(files)

    local_rows = 0
    local_anom = 0
    local_summ = []
    local_anoms_df = []

    for fp in my_files:
        df = pd.read_csv(fp, parse_dates=["timestamp"])
        processed = detect_anomalies(df, z=args.z, roll=args.roll)
        rows = len(processed)
        an = int(processed["is_anomaly"].sum())
        local_rows += rows
        local_anom += an
        local_summ.append({
            "rank": RANK,
            "file": Path(fp).name,
            "rows": rows,
            "anomalies": an,
        })
        local_anoms_df.append(processed.loc[processed["is_anomaly"]].copy())

    total_rows = comm.reduce(local_rows, op=MPI.SUM, root=0)
    total_anom = comm.reduce(local_anom, op=MPI.SUM, root=0)

    all_summ = comm.gather(local_summ, root=0)

    if len(local_anoms_df):
        local_anoms = pd.concat(local_anoms_df, ignore_index=True)
    else:
        local_anoms = pd.DataFrame(columns=["timestamp","device_id","value","zscore"])
    anom_list = comm.gather(local_anoms, root=0)

    t1 = time.perf_counter()

    if RANK == 0:
        ensure_dir(args.out)
        summary = [item for sub in (all_summ or []) for item in sub]
        pd.DataFrame(summary).to_csv(Path(args.out)/"summary.csv", index=False)
        if anom_list:
            pd.concat(anom_list, ignore_index=True).to_csv(Path(args.out)/"anomalies.csv", index=False)
        metrics = {
            "procs": SIZE,
            "files": len(files),
            "total_rows": int(total_rows or 0),
            "total_anomalies": int(total_anom or 0),
            "z": args.z,
            "roll": args.roll,
            "wall_time_sec": round(t1 - t0, 4),
            "throughput_rows_per_sec": round((total_rows or 0) / (t1 - t0 + 1e-9), 2),
        }
        save_json(metrics, str(Path(args.out)/"metrics.json"))
        print(json.dumps(metrics, indent=2))

if __name__ == "__main__":
    main()
