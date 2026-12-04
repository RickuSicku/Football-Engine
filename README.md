# Football Engine

A reproducible, local baseline for tracking visible people in football footage. The project includes five measured SoccerNet Tracking 2023 sequences, a three-setting comparison, an annotated video and CSV export for each run, and a gated defensive-shape prototype. Track IDs are local to a continuous shot; they do not identify named players or teams.

The optional pitch view uses manually supplied field correspondences and defensive track IDs. It computes width and depth only when independent landmark checks, a valid frame interval, and visible defender coverage pass. The real SNMOT-152 demo has no approved calibration, so its physical metrics are intentionally blank.

## Setup

Python 3.10+ is required. An NVIDIA GPU is useful but not required.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[vision,viewer,evaluation]"
```

The first tracking run may download the pretrained `yolo11n.pt` checkpoint. Keep dataset archives, extracted frames, model weights, and generated outputs outside Git. Review the [SoccerNet access and license terms](https://www.soccer-net.org/data) before downloading or sharing clips.

## Week 2 workflow

1. Download SoccerNet Tracking 2023 `train.zip` through the dataset's authorized access route. Extract `SNMOT-060` and two other development sequences. Keep each sequence's `img1`, `gt`, `seqinfo.ini`, and `gameinfo.ini` together. Do not tune on the validation sequences.

   The ranged extractor can fetch one sequence from the public ZIP without saving the full archive: `python tools/extract_remote_sequence.py SNMOT-060 --max-frames 750`. It requires internet access and uses only the selected sequence's files.
2. Inspect one sequence and render a few ground-truth boxes to verify the labels:

   ```powershell
   football-engine inspect data/SNMOT-060 --preview-frames 1,100,500 --out outputs/inspect-060
   ```

3. Run the baseline on up to 750 frames. `--device cpu` works for a functionality check; use `--device 0 --half` for the laptop GPU.

   ```powershell
   football-engine track data/SNMOT-060 --out outputs/060-640 --imgsz 640 --device 0 --half
   football-engine track data/SNMOT-060 --out outputs/060-960 --imgsz 960 --device 0 --half
   ```

4. If IDs fail during camera pans, compare the same frames with `--tracker botsort.yaml`. Run two more sequences with different conditions. Score annotated humans and inspect the frame audit:

   ```powershell
   football-engine evaluate data/SNMOT-060 outputs/060-960 --out outputs/eval-060
   ```

   The evaluator uses `gameinfo.ini` to filter ball annotations and applies an IoU threshold of 0.5. It saves `evaluation.json` and `frame_audit.csv`. See [the measured evaluation](docs/evaluation.md) and [run log](docs/week2-run-log.md).
5. For the pitch extension, copy `examples/calibration.example.json`, replace the example points with **measured coordinates for your clip**, and prepare a `defenders.csv` mapping of `shot_id,track_id,team_id,unit`. Then run:

   ```powershell
   football-engine metrics outputs/060-640/tracks.csv --calibration calibration.json --defenders defenders.csv --out outputs/060-640
   streamlit run src/football_engine/viewer.py -- --run outputs/060-640
   ```

   Calibration requires at least four control correspondences, two separate check landmarks with at most 2 m error, and an explicit valid frame interval. At least three labeled visible defenders must be inside the pitch for a width/depth value. Split or recalibrate at camera cuts and pans. The example calibration file is a format template, not a calibration for SNMOT-060.

## Outputs

- `manifest.csv`: source sequence, split, game ID, frame rate, dimensions, and clock metadata when known.
- `tracks.csv`: one tracked person per frame, with source-frame box, confidence, image footpoint, and shot-local ID. Frame IDs preserve source numbering.
- `frames.csv`: one row per exported frame, including frames with no tracked people.
- `annotated.mp4`: the source frames with boxes, IDs, and short trails.
- `run.json`: model, tracker, settings, package versions, elapsed time, throughput, and peak CUDA memory.
- `pitch_tracks.csv` and `shape.csv`: optional projected positions and defensive width/depth in metres, with a status and missing-data reason on every frame.
- `evaluation.json` and `frame_audit.csv`: human-only IDF1, detection and association counts, and per-frame match audits.

`video_time_s = (frame_id - first_frame_id) / fps`; it is elapsed time within the exported sequence, not the match clock. A box bottom-centre is an approximate footpoint. Physical movement and tactical metrics require checked pitch calibration. A video track ID is not a player identity.

## Demo and evidence

Use [the evaluation and limitations](docs/evaluation.md), [Week 2 checklist](docs/week2-checklist.md), and [demo outline](docs/demo-outline.md). Small, path-sanitized run and score JSONs are committed under `evidence/`. The local `outputs/` folder contains full frame audits and dataset-derived footage and is ignored by Git. The sequence holdout includes different clips from games already used in development, so it is not a new-game validation.

The [final paper](deliverables/Football_Engine_Final_Paper.pdf) and its [editable Word version](deliverables/Football_Engine_Final_Paper.docx) are in `deliverables/`, along with the [Milestone 2 report](deliverables/Football_Engine_Project_Milestone_2.docx).

After the three development runs, `python tools/make_preview.py` creates a silent source reel at `outputs/week2-preview.mp4`. Use the four-minute [video script](deliverables/video_script.md), [captions](deliverables/video_captions.srt), and [recording checklist](docs/recording-checklist.md) to record and export the narrated presentation.

## Tests

```powershell
pip install -e ".[dev]"
pytest -q
```

## References

- [SoccerNet Tracking](https://www.soccer-net.org/tasks/tracking)
- [Ultralytics tracking API](https://docs.ultralytics.com/modes/track/)
- [ByteTrack paper](https://arxiv.org/abs/2110.06864)
- [BoT-SORT paper](https://arxiv.org/abs/2206.14651)
