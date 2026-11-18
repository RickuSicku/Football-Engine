# Week 2 demo outline

Target: 3–5 minutes, ready for November 24.

1. **Question and scope (30 seconds).** Show the short football sequence and state that the baseline tracks visible people, not named players or teams.
2. **Data and pipeline (45 seconds).** Show one SoccerNet sequence, ground-truth overlay, the pretrained person detector, ByteTrack, and the cut reset.
3. **Working output (90 seconds).** Play annotated footage and inspect `tracks.csv` at one frame. Point out source frame ID, elapsed seconds, footpoint, confidence, and shot-local ID.
4. **Three conditions and failures (45–60 seconds).** Show short segments from three sequences and the run log. Describe missed people, occlusions, pans, and ID switches observed in actual runs.
5. **Tactical extension if valid (30–45 seconds).** Show calibrated pitch positions and visible defensive width/depth only when calibration and defender labels were checked against the footage. Explain what the camera cannot see.
6. **Next step (15 seconds).** State the best supported improvement from the observed error log.

The demo should use real processed clips. This repository does not include footage or a prerecorded demo.
