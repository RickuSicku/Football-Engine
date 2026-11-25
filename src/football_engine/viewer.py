"""Streamlit review view for annotated footage and optional pitch metrics."""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import streamlit as st


def _run_dir() -> Path:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--run", type=Path, required=True)
    args, _ = parser.parse_known_args()
    return args.run


@st.cache_data(show_spinner=False)
def _frame(video_path: str, index: int):
    capture = cv2.VideoCapture(video_path)
    capture.set(cv2.CAP_PROP_POS_FRAMES, index)
    ok, frame = capture.read()
    capture.release()
    return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) if ok else None


def _pitch_map(visible: pd.DataFrame) -> np.ndarray:
    """Draw a schematic 105 by 68 metre pitch with available positions only."""
    canvas = np.full((408, 630, 3), (34, 111, 56), dtype=np.uint8)
    def point(x: float, y: float) -> tuple[int, int]:
        return int(30 + x * 570 / 105), int(20 + y * 368 / 68)
    white = (245, 245, 245)
    cv2.rectangle(canvas, point(0, 0), point(105, 68), white, 2)
    cv2.line(canvas, point(52.5, 0), point(52.5, 68), white, 2)
    cv2.circle(canvas, point(52.5, 34), 50, white, 2)
    cv2.rectangle(canvas, point(0, 13.84), point(16.5, 54.16), white, 2)
    cv2.rectangle(canvas, point(88.5, 13.84), point(105, 54.16), white, 2)
    for row in visible.itertuples():
        x, y = point(float(row.pitch_x_m), float(row.pitch_y_m))
        color = (255, 194, 47) if str(row.team_id) in {"home", "left"} else (72, 180, 255)
        cv2.circle(canvas, (x, y), 7, color, -1)
        cv2.putText(canvas, str(row.track_id), (x + 9, y - 5), cv2.FONT_HERSHEY_SIMPLEX, .42, white, 1)
    return canvas


def main() -> None:
    run = _run_dir()
    st.set_page_config(page_title="Football Engine Review", layout="wide")
    st.title("Football Engine Review")
    st.caption("Track IDs identify trajectories within a shot. Pitch positions require manual calibration.")
    video = run / "annotated.mp4"
    tracks_file = run / "tracks.csv"
    if not video.exists() or not tracks_file.exists():
        st.error(f"Run outputs missing from {run}")
        return
    tracks = pd.read_csv(tracks_file)
    frame_map = pd.read_csv(run / "frames.csv")
    capture = cv2.VideoCapture(str(video))
    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = float(capture.get(cv2.CAP_PROP_FPS))
    capture.release()
    if frame_count < 1:
        st.error("The annotated video contains no readable frames")
        return
    st.subheader("Review one frame")
    index = st.slider("Exported frame", 0, frame_count - 1, 0)
    image = _frame(str(video), index)
    left, right = st.columns([3, 2])
    if image is not None:
        left.image(image, caption=f"Elapsed video time {index / fps:.2f} s", width="stretch")
    fid = int(frame_map.iloc[index].frame_id)
    if not tracks.empty:
        current = tracks[tracks.frame_id == fid]
        right.metric("Visible tracked people", len(current))
        right.dataframe(current[["shot_id", "track_id", "confidence", "foot_x_px", "foot_y_px"]], hide_index=True)
    else:
        right.info("No tracked people were exported.")
    labels_file = run / "defenders.csv"
    if labels_file.exists() and not tracks.empty:
        labels = pd.read_csv(labels_file)
        if not labels.empty:
            visible_labels = labels.merge(current[["shot_id", "track_id"]], on=["shot_id", "track_id"])
            right.caption("Manually marked defender candidates visible in this frame")
            right.dataframe(visible_labels[["track_id", "team_id", "unit"]], hide_index=True)
    pitch_file, shape_file = run / "pitch_tracks.csv", run / "shape.csv"
    if pitch_file.exists():
        pitch = pd.read_csv(pitch_file)
        visible = pitch[(pitch.frame_id == fid) & pitch.inside_pitch & pitch.pitch_x_m.notna()]
        right.subheader("Pitch map")
        right.image(_pitch_map(visible), caption="Schematic pitch; only validated positions appear", width="stretch")
        if visible.empty:
            right.info("No validated pitch positions for this frame")
        else:
            right.dataframe(visible[["track_id", "team_id", "unit", "pitch_x_m", "pitch_y_m"]], hide_index=True)
            right.caption("Coordinates are metres from the supplied pitch origin. Off-screen players are absent.")
    if shape_file.exists():
        shape = pd.read_csv(shape_file)
        if not shape.empty:
            st.subheader("Visible defensive shape")
            valid = shape[shape.status == "valid"]
            if not valid.empty:
                st.line_chart(valid, x="video_time_s", y=["width_m", "depth_m"])
            now = shape[shape.frame_id == fid]
            if not now.empty:
                st.dataframe(now[["team_id", "included_track_ids", "visible_defenders", "status", "reason", "width_m", "depth_m"]], hide_index=True)
                if (now.status == "missing").any():
                    st.info("Measurement unavailable: " + ", ".join(sorted(now.loc[now.status == "missing", "reason"].dropna().unique())))
            st.caption("Width and depth include only manually labeled visible defenders; they are not whole-team estimates.")
    with st.expander("Play full annotated clip"):
        st.video(str(video))


if __name__ == "__main__":
    main()
