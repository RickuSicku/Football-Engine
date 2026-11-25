import csv
import json
import sys
import types
from pathlib import Path

import cv2
import numpy as np
import pytest

from football_engine.analysis import build_metrics
from football_engine.evaluate import evaluate
from football_engine.cli import inspect_sequence
from football_engine.pipeline import run_tracking
from football_engine.sequence import load_sequence, read_mot_gt


def _sequence(tmp_path: Path) -> Path:
    root = tmp_path / "SNMOT-TEST"
    (root / "img1").mkdir(parents=True)
    (root / "gt").mkdir()
    (root / "seqinfo.ini").write_text("[Sequence]\nframeRate=25\nimWidth=80\nimHeight=60\n", encoding="utf-8")
    (root / "gameinfo.ini").write_text("[Game]\ngame_id=test-game\nperiod=1\n", encoding="utf-8")
    for fid in (1, 3, 5):
        cv2.imwrite(str(root / "img1" / f"{fid:06d}.jpg"), np.zeros((60, 80, 3), dtype=np.uint8))
    (root / "gt" / "gt.txt").write_text("1,7,10,10,20,30,1,1,1\n", encoding="utf-8")
    return root


class _Tensor:
    def __init__(self, values):
        self.values = np.asarray(values)

    def cpu(self):
        return self

    def numpy(self):
        return self.values

    def int(self):
        return self

    def tolist(self):
        return self.values.tolist()


class _FakeYOLO:
    instances = 0

    def __init__(self, model):
        self.model = model
        _FakeYOLO.instances += 1

    def track(self, frame, **kwargs):
        assert kwargs["persist"] is True
        assert kwargs["classes"] == [0]
        assert kwargs["quantize"] == 32
        boxes = types.SimpleNamespace(xyxy=_Tensor([[10, 10, 30, 40]]),
                                      conf=_Tensor([.75]), id=_Tensor([1]))
        return [types.SimpleNamespace(boxes=boxes)]


def test_inspect_and_track_exports_source_frame_mapping(tmp_path, monkeypatch):
    root = _sequence(tmp_path)
    sequence = load_sequence(root)
    assert [p.stem for p in sequence.images] == ["000001", "000003", "000005"]
    assert read_mot_gt(root)[1][0][0] == 7
    inspect = inspect_sequence(root, tmp_path / "inspection", [1])
    assert inspect["game_id"] == "test-game"
    assert (tmp_path / "inspection" / "gt-000001.jpg").exists()

    _FakeYOLO.instances = 0
    monkeypatch.setitem(sys.modules, "ultralytics", types.SimpleNamespace(YOLO=_FakeYOLO, __version__="test"))
    out = tmp_path / "run"
    summary = run_tracking(sequence, out, model_name="fake.pt", cut_frames={3})
    assert summary["frames"] == 3
    assert _FakeYOLO.instances == 2
    with (out / "frames.csv").open(newline="", encoding="utf-8") as handle:
        frames = list(csv.DictReader(handle))
    assert [(int(r["frame_id"]), int(r["shot_id"])) for r in frames] == [(1, 0), (3, 1), (5, 1)]
    with (out / "tracks.csv").open(newline="", encoding="utf-8") as handle:
        tracks = list(csv.DictReader(handle))
    assert [float(r["video_time_s"]) for r in tracks] == [0, .08, .16]
    assert [float(r["foot_x_px"]) for r in tracks] == [20, 20, 20]
    assert (out / "annotated.mp4").stat().st_size > 0


def test_pitch_metrics_use_labeled_visible_defenders(tmp_path):
    tracks = tmp_path / "tracks.csv"
    fields = ["sequence_id", "shot_id", "frame_id", "video_time_s", "track_id", "foot_x_px", "foot_y_px"]
    with tracks.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for track_id, x, y in [(1, 10, 10), (2, 30, 20), (3, 50, 30)]:
            writer.writerow(dict(sequence_id="test", shot_id=0, frame_id=1, video_time_s=0,
                                 track_id=track_id, foot_x_px=x, foot_y_px=y))
    calibration = tmp_path / "calibration.json"
    calibration.write_text(json.dumps({"shots": [{"shot_id": 0, "pitch_length_m": 105,
        "pitch_width_m": 68, "image_points_px": [[0, 0], [105, 0], [105, 68], [0, 68]],
        "pitch_points_m": [[0, 0], [105, 0], [105, 68], [0, 68]],
        "check_image_points_px": [[20, 20], [40, 40]], "check_pitch_points_m": [[20, 20], [40, 40]],
        "first_valid_frame": 1, "last_valid_frame": 1}]}), encoding="utf-8")
    defenders = tmp_path / "defenders.csv"
    defenders.write_text("shot_id,track_id,team_id,unit\n0,1,home,defense\n0,2,home,defense\n0,3,home,defense\n", encoding="utf-8")
    out = tmp_path / "metrics"
    result = build_metrics(tracks, calibration, defenders, out)
    assert result["shape_frames"] == 1
    with (out / "shape.csv").open(newline="", encoding="utf-8") as handle:
        row = next(csv.DictReader(handle))
    assert float(row["width_m"]) == pytest.approx(20)
    assert float(row["depth_m"]) == pytest.approx(40)
    assert int(row["visible_defenders"]) == 3
    assert row["status"] == "valid"


def test_evaluation_filters_ball_and_scores_perfect_human_track(tmp_path):
    root = _sequence(tmp_path)
    (root / "gameinfo.ini").write_text("[Sequence]\ngameID=4\ntrackletID_7= player team left;10\ntrackletID_8= ball;1\n", encoding="utf-8")
    (root / "gt" / "gt.txt").write_text("1,7,10,10,20,30,1,-1,-1,-1\n1,8,1,1,3,3,1,-1,-1,-1\n", encoding="utf-8")
    run = tmp_path / "run"
    run.mkdir()
    (run / "frames.csv").write_text("export_index,frame_id,video_time_s,shot_id\n0,1,0,0\n", encoding="utf-8")
    (run / "tracks.csv").write_text("frame_id,shot_id,track_id,bbox_x1,bbox_y1,bbox_x2,bbox_y2\n1,0,1,10,10,30,40\n", encoding="utf-8")
    result = evaluate(root, run, tmp_path / "evaluation")
    assert result["gt_human_instances"] == 1
    assert result["idf1"] == pytest.approx(1)
    assert result["precision"] == pytest.approx(1)
    assert result["recall"] == pytest.approx(1)
    assert result["id_switches"] == 0
