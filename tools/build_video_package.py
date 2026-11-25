"""Create a four-minute narration script and matching captions."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "deliverables"

# Ten seconds per cue. The narration is intentionally paced for screen recording.
CUES = [
    ("Title: Football Engine", "This project asks a simple question: can match video make off-ball defensive movement easier for a coach or learner to inspect?"),
    ("Show original SNMOT-152 frame 125", "When I watch a set piece, several players move at once. Following the ball makes changes in defensive spacing hard to notice."),
    ("Show three-stage pipeline diagram", "My first step was to build a reproducible baseline, because any claim about spacing depends on reliable player positions and track continuity."),
    ("Highlight SoccerNet input", "I use SoccerNet Tracking 2023 image sequences. Each frame has a source number, frame rate, dimensions, and ground-truth annotations for later checks."),
    ("Show ground-truth overlay from inspect-SNMOT-152", "I inspected the annotations on sample frames to confirm that the boxes line up. These labels are not fed into the predictions."),
    ("Highlight YOLO11n and ByteTrack", "A pretrained YOLO11n model detects people. ByteTrack associates those detections from frame to frame and assigns IDs within each continuous shot."),
    ("Show annotated SNMOT-060 clip", "Here is the kickoff clip after tracking. Each box has an ID, and the short trail shows where that detected person has moved in the image."),
    ("Pause on SNMOT-060 frame 125", "The camera pans across the field. Pixel motion therefore mixes camera movement with player movement, so these trails are not physical speeds."),
    ("Show tracks.csv and frames.csv", "The run exports source-frame boxes, confidence, bottom-center footpoints, track IDs, and elapsed video time. A separate frame map includes empty frames."),
    ("Show run.json", "The run summary records model, tracker, input size, software versions, source revision, processing time, and peak allocated CUDA memory."),
    ("Show three clip labels", "I ran three ten-second clips from different games: a kickoff with a pan, a sparse goal-area view, and a crowded set piece."),
    ("Show run-log table", "At 960-pixel input on my RTX 4060, those clips processed at 8.40, 8.55, and 7.34 frames per second, respectively."),
    ("Show evaluation table for three development clips", "Human-only evaluation gives IDF1 scores of 71.0, 73.8, and 79.7 percent. These scores use verified annotation roles and half-overlap box matching."),
    ("Show annotated SNMOT-098 clip", "The sparse goal-area clip is easier to follow, but the general person detector can also pick up someone beside the pitch."),
    ("Pause on SNMOT-098 frame 125", "That matters because a tactical display should describe players on the field. An off-pitch detection must be filtered or flagged."),
    ("Show annotated SNMOT-152 clip", "The set-piece clip is harder. Several people overlap near the penalty area, where one box can hide another and IDs can break."),
    ("Pause on SNMOT-152 frame 125", "I preserve the original tracker output so these failures remain visible. Manual labels, if used for a demo, are stored separately."),
    ("Show pitch-coordinate workflow diagram", "The tactical extension maps approximate footpoints to a pitch only after visible field markings support a checked camera calibration."),
    ("Show SNMOT-152 review viewer and pitch map", "I marked six visible black-shirted defender candidates, but could not verify the pitch calibration across this moving view. The map therefore stays empty."),
    ("Show shape.csv missing-data state", "All 250 set-piece frames report calibration missing, with width and depth blank. This prevents an unsupported physical measurement from appearing in the demo."),
    ("Show three-setting evaluation table", "On the same first hundred kickoff frames, IDF1 rises from 85.7 with 640-pixel ByteTrack to 91.0 with 960-pixel BoT-SORT."),
    ("Show two-sequence holdout evaluation table", "Two untouched sequences scored 83.4 and 82.3 percent IDF1. They are sequence holdouts, but share games with development clips, so generalization remains untested."),
    ("Show accessibility note", "The review view keeps readable IDs and text data alongside color. The final video includes captions so its explanation does not rely on audio alone."),
    ("Closing title and repository README", "The deliverable is an inspectable tracking pipeline, measured failures, and a defensive-shape viewer that withholds unverified values. Thank you for watching."),
]


def timestamp(seconds: int) -> str:
    return f"{seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02},000"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    words = sum(len(spoken.split()) for _, spoken in CUES)
    script = ["# Football Engine presentation script", "", "**Runtime:** 4:00 at ten seconds per cue. **Narration:** read each quoted line in the first person. Pause briefly where the sentence ends. The existing 42-second preview reel supplies clip footage; use the run outputs for longer screen recordings.", "", f"**Spoken words:** {words}. Captions are in `video_captions.srt`.", ""]
    srt = []
    for index, (screen, spoken) in enumerate(CUES):
        start, end = index * 10, (index + 1) * 10
        script.extend([f"## {start // 60}:{start % 60:02}–{end // 60}:{end % 60:02}", "", f"**On screen:** {screen}", "", f"**Say:** “{spoken}”", ""])
        srt.extend([str(index + 1), f"{timestamp(start)} --> {timestamp(end)}", spoken, ""])
    (OUT / "video_script.md").write_text("\n".join(script).rstrip() + "\n", encoding="utf-8")
    (OUT / "video_captions.srt").write_text("\n".join(srt).rstrip() + "\n", encoding="utf-8")
    print(f"Wrote 4:00 script, {words} spoken words, and captions")


if __name__ == "__main__":
    main()
