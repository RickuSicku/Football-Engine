# Tracking evaluation and tactical validity

## Protocol

The evaluator reads `gameinfo.ini` to include annotated player, goalkeeper, and referee tracklets and exclude the ball. It reads the original `gt/gt.txt`, without feeding labels to detection or tracking. It matches boxes on each exported source frame at intersection over union at least 0.5, and uses `motmetrics 1.4.0` for IDF1, precision, recall, misses, false positives, and ID switches. Predictions retain shot-local IDs; no manual correction was applied. `frame_audit.csv` stores per-frame GT and prediction counts and maximum possible IoU matches. `evaluation.json` stores the scores. Sanitized run and evaluation JSON files are committed in `evidence/`; full frame audits and videos remain in ignored `outputs/`. HOTA is omitted because a verified HOTA evaluator was not completed.

| Sequence | Scope | Frames | GT humans | IDF1 | Precision | Recall | Misses | False positives | ID switches | Saved evaluation |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| SNMOT-060 | development, game 4 | 250 | 3,845 | 71.0% | 97.3% | 91.4% | 332 | 96 | 29 | `evidence/demo-060/evaluation.json` |
| SNMOT-098 | development, game 6 | 250 | 1,987 | 73.8% | 86.9% | 85.0% | 298 | 255 | 6 | `evidence/demo-098/evaluation.json` |
| SNMOT-152 | development, game 9 | 250 | 5,159 | 79.7% | 98.9% | 83.2% | 869 | 49 | 23 | `evidence/demo-152/evaluation.json` |
| SNMOT-061 | sequence holdout, game 4 | 250 | 4,105 | 83.4% | 94.4% | 87.2% | 527 | 213 | 17 | `evidence/holdout-061/evaluation.json` |
| SNMOT-153 | sequence holdout, game 9 | 250 | 2,050 | 82.3% | 97.7% | 90.4% | 196 | 44 | 9 | `evidence/holdout-153/evaluation.json` |

The holdout was selected before looking at these two sequences' predictions. It is a **sequence holdout, not a game holdout**: the public archive lists 57 train sequences from games 4, 6, and 9, all represented in the three development clips. These results estimate behavior on different clips from familiar games. They do not establish generalization to new games, leagues, or cameras. The first 250 frames of each sequence were processed.

## Controlled configuration comparison

The following scores use exactly frames 1–100 of SNMOT-060 with the same labels and IoU threshold. The 960-pixel BoT-SORT setting did best on this short clip. That result is a local comparison, not evidence of overall superiority.

| Setting | IDF1 | Recall | Misses | ID switches | Saved evaluation |
|---|---:|---:|---:|---:|---|
| 640-pixel ByteTrack | 85.7% | 89.5% | 170 | 9 | `evidence/060-gpu-640/evaluation.json` |
| 960-pixel ByteTrack | 88.8% | 92.5% | 121 | 12 | `evidence/060-gpu-960/evaluation.json` |
| 960-pixel BoT-SORT | 91.0% | 94.1% | 96 | 6 | `evidence/060-gpu-botsort/evaluation.json` |

The processing times are not ranked because the runs differed in cold start and order. A track CSV row is a predicted observation and is never treated as ground-truth recall.

## Failure review

Every frame was scored. An evenly spaced 20-frame audit sample (frames 1, 13, ..., 229) found 27 misses and 9 unmatched predictions in 060; 23 and 21 in 098; 68 and 1 in 152; 48 and 17 in 061; and 19 and 7 in 153. These are sums of sampled frame counts, not the full sequence totals above. The worst missed frames were 172–173 in 060 (up to 6 people missed), 136–138 in 098 (4), 122–123 in 152 (6), 226–229 in 061 (up to 9), and 113–114 in 153 (3). The per-frame source is each run's `frame_audit.csv`; `tools/summarize_evaluation.py` reproduces this summary.

Visual review of annotated and ground-truth frames showed a large camera pan in 060, an off-pitch person detected in 098, and overlapping players near the penalty area in 152. The framewise counts locate errors; they do not by themselves identify the cause. ID switches are the evaluator's sequence counts, not a manual estimate.

## Tactical prototype

The 152 set-piece at frame 125 shows several black-shirted players near the penalty area. Track IDs 10, 11, 17, 20, 23, and 45 were manually marked as candidate members of that visible defending unit in the local demo. Their tactical roles are not independently verified. The view moves, and we could not establish four reliable field correspondences plus two independent check landmarks over a stable interval. `outputs/demo-152/calibration.json` therefore contains no approved shots. The metrics command writes 250 `shape.csv` rows with `status=missing`, `reason=calibration_missing`, and blank width/depth values. `metrics.json` reports zero calibrated rows and zero valid shape frames. The viewer shows the clip, these candidates, an empty schematic pitch, and the missing reason together. This is a functional and honest tactical prototype, not a measured physical shape result.

For a validated shot, the code requires an explicit frame interval, at least four paired image/pitch control points, two additional check points with maximum error no greater than 2 metres, and at least three projected, labeled defenders on a frame. Only then does it report visible-unit width as the difference between maximum and minimum pitch y, and depth as the difference between maximum and minimum pitch x. The check points are independent of the fit. Off-screen players remain unknown, so even a valid result is a visible-unit measurement rather than a whole-team estimate.
