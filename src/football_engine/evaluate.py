"""Human-only MOT evaluation against SoccerNet sequence annotations."""

from __future__ import annotations

import configparser
import csv
import json
from collections import defaultdict
from pathlib import Path

import motmetrics as mm
import numpy as np
from scipy.optimize import linear_sum_assignment

from .sequence import load_sequence, read_mot_gt


def human_ids(sequence_root: Path) -> set[int]:
    info = configparser.ConfigParser(interpolation=None)
    if not info.read(sequence_root / "gameinfo.ini", encoding="utf-8-sig"):
        raise ValueError("gameinfo.ini is required for human-only evaluation")
    result = set()
    for key, value in info["Sequence"].items():
        if not key.startswith("trackletid_"):
            continue
        role = value.split(";", 1)[0].strip().lower()
        if role.startswith(("player", "goalkeeper", "referee")):
            result.add(int(key.split("_", 1)[1]))
    if not result:
        raise ValueError("No human tracklet roles in gameinfo.ini")
    return result


def _read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _iou_distances(truth: np.ndarray, predicted: np.ndarray, min_iou: float) -> np.ndarray:
    """MOT box distance (1 - IoU), with non-matches represented by NaN."""
    result = np.full((len(truth), len(predicted)), np.nan, dtype=float)
    for i, (tx, ty, tw, th) in enumerate(truth):
        for j, (px, py, pw, ph) in enumerate(predicted):
            intersection = max(0, min(tx + tw, px + pw) - max(tx, px)) * max(0, min(ty + th, py + ph) - max(ty, py))
            union = tw * th + pw * ph - intersection
            iou = intersection / union if union > 0 else 0
            if iou >= min_iou:
                result[i, j] = 1 - iou
    return result


def evaluate(sequence_root: Path, run_dir: Path, out: Path, min_iou: float = .5) -> dict:
    if not 0 < min_iou <= 1:
        raise ValueError("min_iou must be in (0, 1]")
    sequence = load_sequence(sequence_root)
    allowed = human_ids(sequence_root)
    gt = read_mot_gt(sequence_root)
    frames = _read_csv(run_dir / "frames.csv")
    predictions = defaultdict(list)
    for row in _read_csv(run_dir / "tracks.csv"):
        predictions[int(row["frame_id"])].append(row)
    accumulator = mm.MOTAccumulator(auto_id=False)
    audits = []
    for frame in frames:
        fid = int(frame["frame_id"])
        truth = [item for item in gt.get(fid, []) if item[0] in allowed]
        predicted = predictions[fid]
        gt_ids = [item[0] for item in truth]
        pred_ids = [int(item["shot_id"]) * 1000000 + int(item["track_id"]) for item in predicted]
        gt_boxes = np.asarray([[x, y, w, h] for _, x, y, w, h in truth], dtype=float).reshape(-1, 4)
        pred_boxes = np.asarray([[float(r["bbox_x1"]), float(r["bbox_y1"]),
                                  float(r["bbox_x2"]) - float(r["bbox_x1"]),
                                  float(r["bbox_y2"]) - float(r["bbox_y1"])] for r in predicted],
                                dtype=float).reshape(-1, 4)
        distances = _iou_distances(gt_boxes, pred_boxes, min_iou)
        accumulator.update(gt_ids, pred_ids, distances, frameid=fid)
        matched = 0
        if distances.size:
            costs = np.where(np.isfinite(distances), distances, 1e6)
            row_ids, col_ids = linear_sum_assignment(costs)
            matched = sum(np.isfinite(distances[i, j]) for i, j in zip(row_ids, col_ids))
        audits.append({"frame_id": fid, "gt_humans": len(truth), "predicted_people": len(predicted),
                       "matched_iou_0_5": int(matched), "misses": len(truth) - matched,
                       "unmatched_predictions": len(predicted) - matched})
    metrics = mm.metrics.create()
    summary = metrics.compute(accumulator, metrics=["idf1", "precision", "recall", "num_switches",
                                                    "num_misses", "num_false_positives", "num_objects"],
                              name=sequence.id).iloc[0]
    result = {"sequence_id": sequence.id, "game_id": sequence.game_id, "frames": len(frames),
              "min_iou": min_iou, "scope": "All annotated human tracklets: player, goalkeeper, referee; ball excluded",
              "evaluator": f"motmetrics {mm.__version__}",
              "idf1": float(summary["idf1"]), "precision": float(summary["precision"]),
              "recall": float(summary["recall"]), "id_switches": int(summary["num_switches"]),
              "misses": int(summary["num_misses"]), "false_positives": int(summary["num_false_positives"]),
              "gt_human_instances": int(summary["num_objects"])}
    out.mkdir(parents=True, exist_ok=True)
    (out / "evaluation.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    with (out / "frame_audit.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(audits[0].keys()))
        writer.writeheader()
        writer.writerows(audits)
    return result
