"""Create a short silent Week 2 review reel from local annotated clips."""

from pathlib import Path

import cv2
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs" / "week2-preview.mp4"
SIZE = (1280, 720)
FPS = 25


def card(writer, heading: str, lines: list[str], seconds: int = 2):
    image = np.full((SIZE[1], SIZE[0], 3), (20, 30, 24), dtype=np.uint8)
    cv2.putText(image, heading, (75, 180), cv2.FONT_HERSHEY_SIMPLEX, 1.4, (255, 255, 255), 3, cv2.LINE_AA)
    for index, line in enumerate(lines):
        cv2.putText(image, line, (80, 270 + index * 54), cv2.FONT_HERSHEY_SIMPLEX,
                    .8, (220, 230, 220), 2, cv2.LINE_AA)
    for _ in range(seconds * FPS):
        writer.write(image)


def clip(writer, path: Path):
    capture = cv2.VideoCapture(str(path))
    if not capture.isOpened():
        raise RuntimeError(f"Could not open {path}")
    frames = 0
    while True:
        ok, image = capture.read()
        if not ok:
            break
        writer.write(cv2.resize(image, SIZE, interpolation=cv2.INTER_AREA))
        frames += 1
    capture.release()
    if frames == 0:
        raise RuntimeError(f"No readable frames in {path}")


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(str(OUTPUT), cv2.VideoWriter_fourcc(*"mp4v"), FPS, SIZE)
    if not writer.isOpened():
        raise RuntimeError("Could not create MP4 preview")
    try:
        card(writer, "FOOTBALL ENGINE  /  WEEK 2", ["Three 10-second SoccerNet tracking runs", "YOLO11n + ByteTrack on RTX 4060"], 3)
        for sid, heading, caption in [
            ("060", "SNMOT-060  /  KICKOFF", "Camera movement changes the image coordinates"),
            ("098", "SNMOT-098  /  GOAL AREA", "Sparse view; sideline personnel may be tracked"),
            ("152", "SNMOT-152  /  SET PIECE", "Crowding and overlap challenge track continuity"),
        ]:
            card(writer, heading, [caption], 2)
            clip(writer, ROOT / "outputs" / f"demo-{sid}" / "annotated.mp4")
        card(writer, "NEXT CHECKPOINT", ["Review missed people and ID switches", "Validate calibration before reporting pitch metrics"], 3)
    finally:
        writer.release()
    print(OUTPUT)


if __name__ == "__main__":
    main()
