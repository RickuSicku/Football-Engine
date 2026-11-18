# Week 2 checklist

Week 2 runs November 17–23. The November 24 checkpoint is a 3–5 minute demo. The attached project plans define the baseline as player detection, persistent shot-local IDs, timestamped position export, and reviewable video. The earlier milestone also asks for a visible defensive unit, pitch mapping, and width/depth when field markings permit.

## Repository deliverables

- [x] Local Git repository and documented Python environment.
- [x] MOT sequence loader with numeric frame ordering and source timestamps.
- [x] Ground-truth inspection overlays. Ground truth is not used as a prediction.
- [x] YOLO11n person detection with explicit ByteTrack configuration and persistent per-frame tracking.
- [x] Camera-cut reset, shot namespace, CSV, annotated MP4, manifest, and run summary.
- [x] Optional manual pitch calibration, defender labels, visible width/depth, and review view.
- [x] Synthetic tests for parsing, frame mapping, cut behavior, exports, and pitch metrics.

## Laptop and dataset evidence still required

- [x] Use ranged access to the public SoccerNet archive; inspect SNMOT-060, SNMOT-098, and SNMOT-152 from distinct game IDs.
- [x] Run 640 and 960 pixel input on the first 100 frames of SNMOT-060 and record timing. The first 640 run was cold, so this is not a fair speed ranking.
- [x] Run three 250-frame sequences end to end on the RTX 4060; preserve `run.json`, `tracks.csv`, and `annotated.mp4` for each locally.
- [ ] Review at least 20 evenly spaced frames and crowded moments per sequence. Log visible misses and ID changes.
- [x] Run a preliminary BoT-SORT comparison on the first 100 frames of SNMOT-060; accuracy still needs visual review.
- [ ] Calibrate a stable shot from real visible field markings and validate on extra landmarks. Supply defender labels only when visually justified.
- [ ] Record a draft and final 3–5 minute demo for November 24.

No performance or accuracy claim should be made before these runs. If calibration is not reliable, show pixel footpoints and report shape metrics as unavailable.
