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

## Laptop and dataset evidence

- [x] Use ranged access to the public SoccerNet archive; inspect SNMOT-060, SNMOT-098, and SNMOT-152 from distinct game IDs.
- [x] Run 640 and 960 pixel input on the first 100 frames of SNMOT-060 and record timing. The first 640 run was cold, so this is not a fair speed ranking.
- [x] Run three 250-frame sequences end to end on the RTX 4060; preserve `run.json`, `tracks.csv`, and `annotated.mp4` for each locally.
- [x] Score all exported frames across five sequences. Summarize misses and unmatched predictions for 20 evenly spaced frames per sequence and document examples of tracking failures. See the [evaluation](evaluation.md).
- [x] Compare ByteTrack at 640 and 960 pixels with BoT-SORT at 960 pixels on the same first 100 frames of SNMOT-060. See the [configuration scores](evaluation.md#controlled-configuration-comparison).
- [ ] Finish the manual review of 20 frames and crowded moments per sequence if closing the original Week 2 checklist. The [run log](week2-run-log.md#visual-review-so-far) lists the frames inspected by hand.
- [ ] Validate a stable shot from real footage using independent landmarks and confirm the defender labels. The set-piece demo currently reports missing calibration and leaves width and depth blank. See the [tactical prototype results](evaluation.md#tactical-prototype).

## Course deliverables

- [x] Prepare the final paper as a [PDF](../deliverables/Football_Engine_Final_Paper.pdf) and an [editable Word document](../deliverables/Football_Engine_Final_Paper.docx).
- [x] Prepare the [four-minute script](../deliverables/video_script.md) and [captions](../deliverables/video_captions.srt).
- [ ] Record the narration, export the 3–5 minute presentation, and review the full export with captions. See the [recording checklist](recording-checklist.md).
- [ ] Confirm submission of the final paper and narrated video through the course submission channel.
