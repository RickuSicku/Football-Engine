# Football Engine presentation script

**Runtime:** 4:00 at ten seconds per cue. **Narration:** read each quoted line in the first person. Pause briefly where the sentence ends. The existing 42-second preview reel supplies clip footage; use the run outputs for longer screen recordings.

**Spoken words:** 517. Captions are in `video_captions.srt`.

## 0:00–0:10

**On screen:** Title: Football Engine

**Say:** “This project asks a simple question: can match video make off-ball defensive movement easier for a coach or learner to inspect?”

## 0:10–0:20

**On screen:** Show original SNMOT-152 frame 125

**Say:** “When I watch a set piece, several players move at once. Following the ball makes changes in defensive spacing hard to notice.”

## 0:20–0:30

**On screen:** Show three-stage pipeline diagram

**Say:** “My first step was to build a reproducible baseline, because any claim about spacing depends on reliable player positions and track continuity.”

## 0:30–0:40

**On screen:** Highlight SoccerNet input

**Say:** “I use SoccerNet Tracking 2023 image sequences. Each frame has a source number, frame rate, dimensions, and ground-truth annotations for later checks.”

## 0:40–0:50

**On screen:** Show ground-truth overlay from inspect-SNMOT-152

**Say:** “I inspected the annotations on sample frames to confirm that the boxes line up. These labels are not fed into the predictions.”

## 0:50–1:00

**On screen:** Highlight YOLO11n and ByteTrack

**Say:** “A pretrained YOLO11n model detects people. ByteTrack associates those detections from frame to frame and assigns IDs within each continuous shot.”

## 1:00–1:10

**On screen:** Show annotated SNMOT-060 clip

**Say:** “Here is the kickoff clip after tracking. Each box has an ID, and the short trail shows where that detected person has moved in the image.”

## 1:10–1:20

**On screen:** Pause on SNMOT-060 frame 125

**Say:** “The camera pans across the field. Pixel motion therefore mixes camera movement with player movement, so these trails are not physical speeds.”

## 1:20–1:30

**On screen:** Show tracks.csv and frames.csv

**Say:** “The run exports source-frame boxes, confidence, bottom-center footpoints, track IDs, and elapsed video time. A separate frame map includes empty frames.”

## 1:30–1:40

**On screen:** Show run.json

**Say:** “The run summary records model, tracker, input size, software versions, source revision, processing time, and peak allocated CUDA memory.”

## 1:40–1:50

**On screen:** Show three clip labels

**Say:** “I ran three ten-second clips from different games: a kickoff with a pan, a sparse goal-area view, and a crowded set piece.”

## 1:50–2:00

**On screen:** Show run-log table

**Say:** “At 960-pixel input on my RTX 4060, those clips processed at 8.40, 8.55, and 7.34 frames per second, respectively.”

## 2:00–2:10

**On screen:** Show evaluation table for three development clips

**Say:** “Human-only evaluation gives IDF1 scores of 71.0, 73.8, and 79.7 percent. These scores use verified annotation roles and half-overlap box matching.”

## 2:10–2:20

**On screen:** Show annotated SNMOT-098 clip

**Say:** “The sparse goal-area clip is easier to follow, but the general person detector can also pick up someone beside the pitch.”

## 2:20–2:30

**On screen:** Pause on SNMOT-098 frame 125

**Say:** “That matters because a tactical display should describe players on the field. An off-pitch detection must be filtered or flagged.”

## 2:30–2:40

**On screen:** Show annotated SNMOT-152 clip

**Say:** “The set-piece clip is harder. Several people overlap near the penalty area, where one box can hide another and IDs can break.”

## 2:40–2:50

**On screen:** Pause on SNMOT-152 frame 125

**Say:** “I preserve the original tracker output so these failures remain visible. Manual labels, if used for a demo, are stored separately.”

## 2:50–3:00

**On screen:** Show pitch-coordinate workflow diagram

**Say:** “The tactical extension maps approximate footpoints to a pitch only after visible field markings support a checked camera calibration.”

## 3:00–3:10

**On screen:** Show SNMOT-152 review viewer and pitch map

**Say:** “I marked six visible black-shirted defender candidates, but could not verify the pitch calibration across this moving view. The map therefore stays empty.”

## 3:10–3:20

**On screen:** Show shape.csv missing-data state

**Say:** “All 250 set-piece frames report calibration missing, with width and depth blank. This prevents an unsupported physical measurement from appearing in the demo.”

## 3:20–3:30

**On screen:** Show three-setting evaluation table

**Say:** “On the same first hundred kickoff frames, IDF1 rises from 85.7 with 640-pixel ByteTrack to 91.0 with 960-pixel BoT-SORT.”

## 3:30–3:40

**On screen:** Show two-sequence holdout evaluation table

**Say:** “Two untouched sequences scored 83.4 and 82.3 percent IDF1. They are sequence holdouts, but share games with development clips, so generalization remains untested.”

## 3:40–3:50

**On screen:** Show accessibility note

**Say:** “The review view keeps readable IDs and text data alongside color. The final video includes captions so its explanation does not rely on audio alone.”

## 3:50–4:00

**On screen:** Closing title and repository README

**Say:** “The deliverable is an inspectable tracking pipeline, measured failures, and a defensive-shape viewer that withholds unverified values. Thank you for watching.”
