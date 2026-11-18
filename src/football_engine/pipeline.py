"""Sequential YOLO tracking with auditable exports."""

from __future__ import annotations

import csv
import hashlib
import json
import platform
import shutil
import time
from collections import defaultdict, deque
from pathlib import Path

import cv2

from .sequence import Sequence, frame_id


TRACK_FIELDS = ["sequence_id", "shot_id", "frame_id", "video_time_s", "track_id",
                "bbox_x1", "bbox_y1", "bbox_x2", "bbox_y2", "confidence", "foot_x_px", "foot_y_px"]


def _write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def _box_rows(result, sequence_id: str, shot_id: int, fid: int, elapsed: float) -> list[dict]:
    boxes = result.boxes
    if boxes is None or boxes.id is None:
        return []
    coordinates = boxes.xyxy.cpu().numpy()
    confidences = boxes.conf.cpu().numpy()
    identities = boxes.id.int().cpu().tolist()
    rows = []
    for box, confidence, track_id in zip(coordinates, confidences, identities):
        x1, y1, x2, y2 = (float(value) for value in box)
        rows.append({"sequence_id": sequence_id, "shot_id": shot_id,
                     "frame_id": fid, "video_time_s": round(elapsed, 6),
                     "track_id": int(track_id), "bbox_x1": round(x1, 2),
                     "bbox_y1": round(y1, 2), "bbox_x2": round(x2, 2),
                     "bbox_y2": round(y2, 2), "confidence": round(float(confidence), 5),
                     "foot_x_px": round((x1 + x2) / 2, 2), "foot_y_px": round(y2, 2)})
    return rows


def _draw(frame, rows: list[dict], trails: dict[tuple[int, int], deque]) -> None:
    for row in rows:
        shot_id, track_id = row["shot_id"], row["track_id"]
        x1, y1, x2, y2 = (int(row[key]) for key in ("bbox_x1", "bbox_y1", "bbox_x2", "bbox_y2"))
        color = (40 + (track_id * 53) % 180, 80 + (track_id * 97) % 150, 50 + (track_id * 29) % 190)
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(frame, f"S{shot_id} ID {track_id}", (x1, max(18, y1 - 5)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2, cv2.LINE_AA)
        point = (int(row["foot_x_px"]), int(row["foot_y_px"]))
        path = trails[(shot_id, track_id)]
        path.append(point)
        for a, b in zip(path, list(path)[1:]):
            cv2.line(frame, a, b, color, 2)
        cv2.circle(frame, point, 3, color, -1)


def run_tracking(sequence: Sequence, out: Path, *, model_name: str = "yolo11n.pt",
                 tracker: str = "bytetrack.yaml", imgsz: int = 640, confidence: float = 0.1,
                 device: str = "cpu", half: bool = False, max_frames: int | None = None,
                 cut_frames: set[int] | None = None, split: str = "development",
                 dataset_revision: str = "unknown") -> dict:
    """Run one sequence; preserve model state within a shot and reset it at cuts."""
    try:
        from ultralytics import YOLO, __version__ as ultralytics_version
    except ImportError as exc:
        raise RuntimeError('Install the vision extras: pip install -e ".[vision]"') from exc
    if half and device == "cpu":
        raise ValueError("--half requires a CUDA device")
    if max_frames is not None and max_frames < 1:
        raise ValueError("max_frames must be positive")
    if not 0 <= confidence <= 1:
        raise ValueError("confidence must be between 0 and 1")
    out.mkdir(parents=True, exist_ok=True)
    frames = sequence.images[:max_frames]
    cuts = set(cut_frames or ())
    unknown_cuts = cuts - {frame_id(p) for p in frames}
    if unknown_cuts:
        raise ValueError(f"Cut frames absent from selected sequence: {sorted(unknown_cuts)}")
    model = YOLO(model_name)
    video = cv2.VideoWriter(str(out / "annotated.mp4"), cv2.VideoWriter_fourcc(*"mp4v"),
                            sequence.fps, (sequence.width, sequence.height))
    if not video.isOpened():
        raise RuntimeError("Could not open MP4 writer")
    rows: list[dict] = []
    frame_rows: list[dict] = []
    trails: dict[tuple[int, int], deque] = defaultdict(lambda: deque(maxlen=20))
    failures: list[dict] = []
    shot_id = 0
    first_id = frame_id(frames[0])
    start = time.perf_counter()
    processed = 0
    try:
        for image in frames:
            fid = frame_id(image)
            if fid in cuts and fid != first_id:
                shot_id += 1
                model = YOLO(model_name)  # fresh tracker namespace after a cut
                trails.clear()
            frame = cv2.imread(str(image))
            if frame is None or frame.shape[:2] != (sequence.height, sequence.width):
                failures.append({"frame_id": fid, "reason": "unreadable image or dimension mismatch"})
                raise RuntimeError(f"Unreadable or wrong-sized image: {image}")
            elapsed = (fid - first_id) / sequence.fps
            frame_rows.append({"export_index": processed, "frame_id": fid,
                               "video_time_s": round(elapsed, 6), "shot_id": shot_id})
            result = model.track(frame, persist=True, tracker=tracker, classes=[0],
                                 conf=confidence, imgsz=imgsz, device=device,
                                 quantize=16 if half else 32,
                                 verbose=False)[0]
            current = _box_rows(result, sequence.id, shot_id, fid, elapsed)
            rows.extend(current)
            _draw(frame, current, trails)
            cv2.putText(frame, f"Frame {fid}  t={elapsed:.2f}s", (20, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2, cv2.LINE_AA)
            video.write(frame)
            processed += 1
    finally:
        video.release()
        if failures:
            (out / "failures.json").write_text(json.dumps(failures, indent=2), encoding="utf-8")
    runtime = time.perf_counter() - start
    _write_csv(out / "tracks.csv", TRACK_FIELDS, rows)
    _write_csv(out / "frames.csv", ["export_index", "frame_id", "video_time_s", "shot_id"], frame_rows)
    _write_csv(out / "manifest.csv",
               ["sequence_id", "dataset_revision", "game_id", "split", "fps", "width", "height", "period", "clock_start"],
               [{"sequence_id": sequence.id, "dataset_revision": dataset_revision,
                 "game_id": sequence.game_id, "split": split, "fps": sequence.fps,
                 "width": sequence.width, "height": sequence.height,
                 "period": sequence.period, "clock_start": sequence.clock_start}])
    try:
        import torch
        peak_vram_mb = round(torch.cuda.max_memory_allocated() / 1024**2, 1) if device != "cpu" and torch.cuda.is_available() else None
        torch_version = torch.__version__
    except ImportError:
        peak_vram_mb, torch_version = None, None
    tracker_source = Path(tracker)
    if tracker_source.is_file():
        shutil.copyfile(tracker_source, out / "tracker.yaml")
    else:
        try:
            from ultralytics.utils import ROOT
            bundled = Path(ROOT) / "cfg" / "trackers" / tracker
            if bundled.is_file():
                shutil.copyfile(bundled, out / "tracker.yaml")
        except ImportError:
            pass
    summary = {"sequence_id": sequence.id, "model": model_name, "tracker": tracker,
               "imgsz": imgsz, "confidence": confidence, "device": device, "half": half,
               "cut_frames": sorted(cuts), "frames": processed, "tracks_rows": len(rows),
               "elapsed_s": round(runtime, 3), "processing_fps": round(processed / runtime, 3) if runtime else None,
               "peak_vram_mb": peak_vram_mb, "python": platform.python_version(),
               "opencv": cv2.__version__, "torch": torch_version,
               "ultralytics": ultralytics_version, "dataset_revision": dataset_revision,
               "source": str(sequence.root),
               "model_sha256": _sha256(Path(model_name)) if Path(model_name).is_file() else None,
               "tracker_sha256": _sha256(out / "tracker.yaml") if (out / "tracker.yaml").is_file() else None}
    (out / "run.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
