"""Publish small, path-sanitized score and run summaries without footage or weights."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

RUNS = {
    "demo-060": "eval-demo-060",
    "demo-098": "eval-demo-098",
    "demo-152": "eval-demo-152",
    "holdout-061": "eval-holdout-061",
    "holdout-153": "eval-holdout-153",
    "060-gpu-640": "eval-060-gpu-640",
    "060-gpu-960": "eval-060-gpu-960",
    "060-gpu-botsort": "eval-060-gpu-botsort",
}

for run_name, eval_name in RUNS.items():
    source = ROOT / "outputs" / run_name
    target = ROOT / "evidence" / run_name
    target.mkdir(parents=True, exist_ok=True)
    run = json.loads((source / "run.json").read_text(encoding="utf-8"))
    run["source"] = f"data/{run['sequence_id']}"
    evaluation = json.loads((ROOT / "outputs" / eval_name / "evaluation.json").read_text(encoding="utf-8"))
    (target / "run.json").write_text(json.dumps(run, indent=2) + "\n", encoding="utf-8")
    (target / "evaluation.json").write_text(json.dumps(evaluation, indent=2) + "\n", encoding="utf-8")
    print(target.relative_to(ROOT))
