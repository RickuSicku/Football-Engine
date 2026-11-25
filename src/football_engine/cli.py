"""Command line interface for the Week 2 pipeline."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import cv2

from .analysis import build_metrics
from .pipeline import run_tracking
from .sequence import frame_id, load_sequence, read_mot_gt


def inspect_sequence(root: Path, out: Path, frames: list[int]) -> dict:
    sequence = load_sequence(root)
    gt = read_mot_gt(root)
    out.mkdir(parents=True, exist_ok=True)
    image_lookup = {frame_id(path): path for path in sequence.images}
    for fid in frames:
        if fid not in image_lookup:
            raise ValueError(f"Frame {fid} absent from {sequence.id}")
        image = cv2.imread(str(image_lookup[fid]))
        if image is None:
            raise RuntimeError(f"Unreadable image: {image_lookup[fid]}")
        for obj, x, y, w, h in gt.get(fid, []):
            cv2.rectangle(image, (round(x), round(y)), (round(x + w), round(y + h)), (0, 255, 0), 2)
            cv2.putText(image, str(obj), (round(x), max(15, round(y) - 4)),
                        cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 255, 0), 1)
        cv2.imwrite(str(out / f"gt-{fid:06d}.jpg"), image)
    summary = {"sequence_id": sequence.id, "frames": len(sequence.images),
               "first_frame_id": frame_id(sequence.images[0]), "last_frame_id": frame_id(sequence.images[-1]),
               "fps": sequence.fps, "width": sequence.width, "height": sequence.height,
               "ground_truth_frames": len(gt), "game_id": sequence.game_id,
               "period": sequence.period, "clock_start": sequence.clock_start}
    (out / "inspect.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="football-engine")
    sub = p.add_subparsers(dest="command", required=True)
    inspect = sub.add_parser("inspect", help="Check a SoccerNet sequence and render GT overlays")
    inspect.add_argument("sequence", type=Path)
    inspect.add_argument("--out", type=Path, required=True)
    inspect.add_argument("--preview-frames", default="1,100,500")
    track = sub.add_parser("track", help="Track visible people and export video/CSV")
    track.add_argument("sequence", type=Path)
    track.add_argument("--out", type=Path, required=True)
    track.add_argument("--model", default="yolo11n.pt")
    track.add_argument("--tracker", default="bytetrack.yaml")
    track.add_argument("--imgsz", type=int, default=640)
    track.add_argument("--conf", type=float, default=.1)
    track.add_argument("--device", default="cpu")
    track.add_argument("--half", action="store_true")
    track.add_argument("--max-frames", type=int)
    track.add_argument("--cut-frames", default="")
    track.add_argument("--split", default="development")
    track.add_argument("--dataset-revision", default="unknown")
    metrics = sub.add_parser("metrics", help="Project tracks and measure visible defensive shape")
    metrics.add_argument("tracks", type=Path)
    metrics.add_argument("--calibration", type=Path, required=True)
    metrics.add_argument("--defenders", type=Path, required=True)
    metrics.add_argument("--out", type=Path, required=True)
    evaluation = sub.add_parser("evaluate", help="Score annotated humans using motmetrics")
    evaluation.add_argument("sequence", type=Path)
    evaluation.add_argument("run", type=Path)
    evaluation.add_argument("--out", type=Path, required=True)
    return p


def main() -> None:
    args = parser().parse_args()
    if args.command == "inspect":
        result = inspect_sequence(args.sequence, args.out,
                                  [int(x.strip()) for x in args.preview_frames.split(",") if x.strip()])
    elif args.command == "track":
        result = run_tracking(load_sequence(args.sequence), args.out, model_name=args.model,
                              tracker=args.tracker, imgsz=args.imgsz, confidence=args.conf,
                              device=args.device, half=args.half, max_frames=args.max_frames,
                              cut_frames={int(x.strip()) for x in args.cut_frames.split(",") if x.strip()},
                              split=args.split, dataset_revision=args.dataset_revision)
    elif args.command == "metrics":
        result = build_metrics(args.tracks, args.calibration, args.defenders, args.out)
    else:
        from .evaluate import evaluate
        result = evaluate(args.sequence, args.run, args.out)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
