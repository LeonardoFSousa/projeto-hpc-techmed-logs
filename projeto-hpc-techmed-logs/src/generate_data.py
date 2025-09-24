from __future__ import annotations
import argparse, numpy as np, pandas as pd
from pathlib import Path
from datetime import datetime, timedelta

RNG = np.random.default_rng(42)

def synth_series(n: int, base: float = 50.0, noise: float = 2.0, drift: float = 0.001):
    t = np.arange(n, dtype=float)
    series = base + drift * t + RNG.normal(0, noise, size=n)
    return series

def inject_anomalies(x: np.ndarray, rate: float = 0.001, magnitude: float = 6.0):
    n = len(x)
    k = max(1, int(n * rate))
    idx = RNG.choice(n, size=k, replace=False)
    x[idx] += RNG.normal(0, magnitude, size=k) * np.sign(RNG.normal(0, 1, size=k))
    return idx

def make_file(path: Path, device_id: int, rows: int, start_time: datetime):
    ts = [start_time + timedelta(seconds=i) for i in range(rows)]
    vals = synth_series(rows)
    anom_idx = inject_anomalies(vals, rate=0.002)
    import pandas as pd
    df = pd.DataFrame({
        "timestamp": ts,
        "device_id": device_id,
        "value": vals,
    })
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return len(anom_idx)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data_sample", help="pasta de saída")
    ap.add_argument("--devices", type=int, default=6)
    ap.add_argument("--files", type=int, default=4, help="arquivos por device")
    ap.add_argument("--rows", type=int, default=100_000)
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    total_anom = 0
    now = datetime.utcnow().replace(microsecond=0)
    for d in range(args.devices):
        for f in range(args.files):
            p = out / f"device{d:02d}_part{f:02d}.csv"
            total_anom += make_file(p, device_id=d, rows=args.rows, start_time=now)

    print(f"Dados gerados em {out}. Anomalias injetadas (aprox): {total_anom}")

if __name__ == "__main__":
    main()
