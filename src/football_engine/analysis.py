"""Manual pitch calibration and visible defensive shape measurements."""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

import cv2
import numpy as np


def load_calibration(path: Path) -> dict[int, dict]:
    """A frame-bounded homography per shot with independent landmark checks."""
    source = json.loads(path.read_text(encoding="utf-8"))
    result = {}
    for item in source["shots"]:
        shot_id = int(item["shot_id"])
        if shot_id in result:
            raise ValueError(f"Duplicate shot calibration {shot_id}")
        image = np.asarray(item["image_points_px"], dtype=np.float32)
        pitch = np.asarray(item["pitch_points_m"], dtype=np.float32)
        if image.shape != pitch.shape or image.ndim != 2 or image.shape[1] != 2 or len(image) < 4:
            raise ValueError(f"Shot {shot_id} needs at least four paired 2D points")
        matrix, mask = cv2.findHomography(image, pitch, method=0)
        if matrix is None or not np.isfinite(matrix).all():
            raise ValueError(f"Could not calibrate shot {shot_id}")
        transformed = cv2.perspectiveTransform(image.reshape(-1, 1, 2), matrix).reshape(-1, 2)
        error = float(np.linalg.norm(transformed - pitch, axis=1).mean())
        checks_px = np.asarray(item.get("check_image_points_px", []), dtype=np.float32).reshape(-1, 2)
        checks_m = np.asarray(item.get("check_pitch_points_m", []), dtype=np.float32).reshape(-1, 2)
        if checks_px.shape != checks_m.shape:
            raise ValueError(f"Shot {shot_id} check points must be paired")
        check_error = None
        if len(checks_px) >= 2:
            projected = cv2.perspectiveTransform(checks_px.reshape(-1, 1, 2), matrix).reshape(-1, 2)
            check_error = float(np.linalg.norm(projected - checks_m, axis=1).max())
        first = int(item.get("first_valid_frame", -1))
        last = int(item.get("last_valid_frame", -1))
        if first < 1 or last < first:
            raise ValueError(f"Shot {shot_id} needs an explicit valid frame interval")
        result[shot_id] = {"matrix": matrix, "mean_control_error_m": error,
                           "max_check_error_m": check_error,
                           "validated": check_error is not None and check_error <= 2.0,
                           "first_valid_frame": first, "last_valid_frame": last,
                           "pitch_length_m": float(item.get("pitch_length_m", 105)),
                           "pitch_width_m": float(item.get("pitch_width_m", 68))}
    return result


def _read_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _write_rows(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def build_metrics(tracks_csv: Path, calibration_json: Path, defenders_csv: Path,
                  out: Path) -> dict:
    calibration = load_calibration(calibration_json)
    labels = {}
    for row in _read_rows(defenders_csv):
        key = (int(row["shot_id"]), int(row["track_id"]))
        if key in labels:
            raise ValueError(f"Duplicate defender label: {key}")
        labels[key] = row
    pitch_rows = []
    units = defaultdict(list)
    source_rows = _read_rows(tracks_csv)
    frame_file = tracks_csv.with_name("frames.csv")
    frame_keys = [(int(r["shot_id"]), int(r["frame_id"]), r["video_time_s"]) for r in _read_rows(frame_file)] if frame_file.exists() else sorted({(int(r["shot_id"]), int(r["frame_id"]), r["video_time_s"]) for r in source_rows})
    for row in source_rows:
        shot_id, track_id = int(row["shot_id"]), int(row["track_id"])
        fid = int(row["frame_id"])
        config = calibration.get(shot_id)
        if config is None or not config["validated"] or not config["first_valid_frame"] <= fid <= config["last_valid_frame"]:
            continue
        point = np.array([[[float(row["foot_x_px"]), float(row["foot_y_px"])]]], dtype=np.float32)
        x, y = cv2.perspectiveTransform(point, config["matrix"])[0, 0]
        length = config["pitch_length_m"]
        width = config["pitch_width_m"]
        inside = bool(np.isfinite([x, y]).all() and 0 <= x <= length and 0 <= y <= width)
        label = labels.get((shot_id, track_id), {})
        record = {"sequence_id": row["sequence_id"], "shot_id": shot_id,
                  "frame_id": fid, "video_time_s": row["video_time_s"],
                  "track_id": track_id, "pitch_x_m": round(float(x), 3) if inside else "",
                  "pitch_y_m": round(float(y), 3) if inside else "", "inside_pitch": inside,
                  "team_id": label.get("team_id", ""), "unit": label.get("unit", ""),
                  "calibration_check_error_m": round(config["max_check_error_m"], 3)}
        pitch_rows.append(record)
        if inside and record["unit"] == "defense" and record["team_id"]:
            units[(record["sequence_id"], shot_id, record["frame_id"], record["team_id"])].append(record)
    shape_rows = []
    teams = sorted({row["team_id"] for row in labels.values() if row.get("unit") == "defense" and row.get("team_id")})
    sequence_id = source_rows[0]["sequence_id"] if source_rows else tracks_csv.parent.name
    for shot_id, fid, time_s in frame_keys:
        config = calibration.get(shot_id)
        for team in teams or [""]:
            players = units.get((sequence_id, shot_id, fid, team), [])
            reason = ""
            if config is None:
                reason = "calibration_missing"
            elif not config["validated"]:
                reason = "calibration_unverified"
            elif not config["first_valid_frame"] <= fid <= config["last_valid_frame"]:
                reason = "calibration_out_of_range"
            elif not team:
                reason = "defenders_unlabeled"
            elif len(players) < 3:
                reason = "insufficient_visible_defenders"
            xs = [p["pitch_x_m"] for p in players]
            ys = [p["pitch_y_m"] for p in players]
            shape_rows.append({"sequence_id": sequence_id, "shot_id": shot_id, "frame_id": fid,
                               "video_time_s": time_s, "team_id": team,
                               "included_track_ids": ";".join(str(p["track_id"]) for p in players),
                               "visible_defenders": len(players), "status": "valid" if not reason else "missing",
                               "reason": reason, "width_m": round(max(ys) - min(ys), 3) if not reason else "",
                               "depth_m": round(max(xs) - min(xs), 3) if not reason else ""})
    out.mkdir(parents=True, exist_ok=True)
    _write_rows(out / "pitch_tracks.csv",
                ["sequence_id", "shot_id", "frame_id", "video_time_s", "track_id", "pitch_x_m", "pitch_y_m", "inside_pitch", "team_id", "unit", "calibration_check_error_m"], pitch_rows)
    _write_rows(out / "shape.csv",
                ["sequence_id", "shot_id", "frame_id", "video_time_s", "team_id", "included_track_ids", "visible_defenders", "status", "reason", "width_m", "depth_m"], shape_rows)
    summary = {"calibrated_rows": sum(row["inside_pitch"] for row in pitch_rows),
               "shape_frames": sum(row["status"] == "valid" for row in shape_rows),
               "calibration": {str(shot): {"validated": info["validated"], "max_check_error_m": info["max_check_error_m"], "first_valid_frame": info["first_valid_frame"], "last_valid_frame": info["last_valid_frame"]} for shot, info in calibration.items()},
               "note": "Visible labeled defenders only; missing/off-screen players are excluded"}
    (out / "metrics.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
