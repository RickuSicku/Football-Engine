"""Streamlit review view for annotated footage and optional pitch metrics."""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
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
        left.image(image, caption=f"Elapsed video time {index / fps:.2f} s", use_container_width=True)
    fid = int(frame_map.iloc[index].frame_id)
    if not tracks.empty:
        current = tracks[tracks.frame_id == fid]
        right.metric("Visible tracked people", len(current))
        right.dataframe(current[["shot_id", "track_id", "confidence", "foot_x_px", "foot_y_px"]], hide_index=True)
    else:
        right.info("No tracked people were exported.")
    pitch_file, shape_file = run / "pitch_tracks.csv", run / "shape.csv"
    if pitch_file.exists() and fid is not None:
        pitch = pd.read_csv(pitch_file)
        visible = pitch[(pitch.frame_id == fid) & pitch.inside_pitch & pitch.pitch_x_m.notna()]
        st.subheader("Calibrated visible positions")
        if visible.empty:
            st.info("No calibrated positions for this frame")
        else:
            st.scatter_chart(visible, x="pitch_x_m", y="pitch_y_m", color="team_id" if visible.team_id.notna().any() else None)
            st.caption("Coordinates are metres from the supplied pitch origin. Off-screen players are absent.")
    if shape_file.exists() and fid is not None:
        shape = pd.read_csv(shape_file)
        if not shape.empty:
            st.subheader("Visible defensive shape")
            st.line_chart(shape, x="video_time_s", y=["width_m", "depth_m"])
            now = shape[shape.frame_id == fid]
            if not now.empty:
                st.dataframe(now[["team_id", "visible_defenders", "width_m", "depth_m"]], hide_index=True)
            st.caption("Width and depth include only manually labeled visible defenders; they are not whole-team estimates.")
    with st.expander("Play full annotated clip"):
        st.video(str(video))


if __name__ == "__main__":
    main()
