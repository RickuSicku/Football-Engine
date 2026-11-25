"""Print a short, reproducible review of saved frame audits."""

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

for sequence in ("060", "098", "152", "061", "153"):
    group = "holdout" if sequence in {"061", "153"} else "demo"
    path = ROOT / "outputs" / f"eval-{group}-{sequence}" / "frame_audit.csv"
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    top = sorted(rows, key=lambda row: int(row["misses"]), reverse=True)[:3]
    sampled = rows[::12][:20]
    print(sequence, "worst frames", [(r["frame_id"], r["misses"]) for r in top],
          "20-frame sampled misses", sum(int(r["misses"]) for r in sampled),
          "sampled unmatched predictions", sum(int(r["unmatched_predictions"]) for r in sampled))
