# Week 2 run log

Record one row per run. Use the same frames when comparing settings.

| Date | Sequence and conditions | Model / size / tracker | Frames | Processing FPS | Peak allocated CUDA MB | Visible misses | ID switches | Notes |
|---|---|---|---:|---:|---:|---:|---:|---|
| Nov 18 | SNMOT-060, kickoff and camera pan | YOLO11n / 960 / ByteTrack | 250 | 8.40 | 61.9 | Not counted | Not counted | 3,609 track rows; pan makes one fixed homography invalid. |
| Nov 18 | SNMOT-098, sparse goal area | YOLO11n / 960 / ByteTrack | 250 | 8.55 | 61.9 | Not counted | Not counted | 1,944 track rows; sideline personnel also detected. |
| Nov 18 | SNMOT-152, crowded set piece | YOLO11n / 960 / ByteTrack | 250 | 7.34 | 61.9 | Not counted | Not counted | 4,339 track rows; overlapping people are a clear failure risk. |
| Nov 18 | SNMOT-060, first 100 frames | YOLO11n / 640 / ByteTrack | 100 | 4.82 | 48.5 | Not counted | Not counted | Cold run; 1,501 track rows. |
| Nov 18 | SNMOT-060, first 100 frames | YOLO11n / 960 / ByteTrack | 100 | 6.04 | 61.9 | Not counted | Not counted | Warm run; 1,540 track rows. |
| Nov 18 | SNMOT-060, first 100 frames | YOLO11n / 960 / BoT-SORT | 100 | 5.10 | 61.9 | Not counted | Not counted | 1,563 track rows; no accuracy ranking inferred. |

The FPS values include image read, model warm-up, drawing, and MP4 encoding. The CUDA figure is PyTorch's peak allocated memory, not total device use. Comparison order and warm-up differ, so these runs do not establish which setting is faster or more accurate. Track row counts are not detection recall. The dataset revision for the source archive is `3777f456d908570e10b19e7354744640e77c351e`.

## Clip selection

| Sequence | Game ID | Split | Why selected | Camera cuts | License / access note |
|---|---|---|---|---|---|
| SNMOT-060 | 4 | development | Kickoff and camera pan | Pan within the 10-second clip; no hard cut verified | Public SoccerNet Tracking 2023 archive; check dataset terms before sharing footage. |
| SNMOT-098 | 6 | development | Sparse goal-area view | No hard cut observed in sampled frames | Same archive. |
| SNMOT-152 | 9 | development | Crowded set piece with overlap | No hard cut observed in sampled frames | Same archive. |

## Visual review so far

Ground-truth overlays were checked at frames 1, 125, and 250 of SNMOT-098 and SNMOT-152, and at frames 1, 50, and 100 of SNMOT-060. Annotated predictions were checked at frame 125 of each ten-second run and frame 50 of the first SNMOT-060 run. In the sampled SNMOT-098 frame, the detector also tracked a person off the pitch. In SNMOT-152, overlapping players in the center are difficult to separate. In SNMOT-060, the camera view has shifted substantially by frame 125, so a single calibration from kickoff would be misleading. A 20-frame-per-sequence review and manual error counts remain before the demo.

Keep validation game IDs distinct from development game IDs. Preserve uncorrected predictions for any later scoring. If demo tracks are manually corrected, state that clearly and keep the original CSV.
