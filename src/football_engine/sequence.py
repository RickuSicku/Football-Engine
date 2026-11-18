"""Read SoccerNet MOT-style sequences without changing source annotations."""

from __future__ import annotations

import configparser
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Sequence:
    root: Path
    images: tuple[Path, ...]
    fps: float
    width: int
    height: int
    game_id: str
    period: str
    clock_start: str

    @property
    def id(self) -> str:
        return self.root.name


def _read_ini(path: Path) -> configparser.ConfigParser:
    parser = configparser.ConfigParser(interpolation=None)
    if path.exists():
        parser.read(path, encoding="utf-8-sig")
    return parser


def _metadata_value(parser: configparser.ConfigParser, *keys: str) -> str:
    for section in parser.sections():
        for key in keys:
            if parser.has_option(section, key):
                return parser.get(section, key)
    return ""


def load_sequence(root: str | Path) -> Sequence:
    root = Path(root).resolve()
    image_dir = root / "img1"
    if not image_dir.is_dir():
        raise ValueError(f"Missing image directory: {image_dir}")
    images = tuple(sorted(
        (p for p in image_dir.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"}),
        key=lambda p: (int(p.stem) if p.stem.isdigit() else float("inf"), p.name),
    ))
    if not images:
        raise ValueError(f"No images in {image_dir}")
    ids = [frame_id(p) for p in images]
    if len(ids) != len(set(ids)) or ids != sorted(ids):
        raise ValueError("Frame filenames must have unique numeric IDs")
    seq = _read_ini(root / "seqinfo.ini")
    game = _read_ini(root / "gameinfo.ini")
    fps = float(_metadata_value(seq, "frameRate", "fps") or 0)
    width = int(_metadata_value(seq, "imWidth", "width") or 0)
    height = int(_metadata_value(seq, "imHeight", "height") or 0)
    if fps <= 0 or width <= 0 or height <= 0:
        raise ValueError("seqinfo.ini must provide positive frameRate, imWidth, and imHeight")
    clock_start = _metadata_value(game, "gameTimeStart", "clock_start", "start_time")
    period = _metadata_value(game, "period", "half") or (clock_start.split(" - ", 1)[0] if " - " in clock_start else "")
    return Sequence(root, images, fps, width, height,
                    _metadata_value(game, "game_id", "gameId", "game"),
                    period, clock_start)


def frame_id(image: Path) -> int:
    try:
        return int(image.stem)
    except ValueError as exc:
        raise ValueError(f"Non-numeric frame filename: {image.name}") from exc


def read_mot_gt(root: str | Path) -> dict[int, list[tuple[int, float, float, float, float]]]:
    """Return frame -> (id, left, top, width, height) from the first six MOT columns."""
    path = Path(root) / "gt" / "gt.txt"
    rows: dict[int, list[tuple[int, float, float, float, float]]] = {}
    if not path.exists():
        return rows
    for line_number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        fields = [x.strip() for x in line.split(",")]
        if len(fields) < 6:
            raise ValueError(f"{path}:{line_number}: expected at least six columns")
        frame, obj = int(fields[0]), int(fields[1])
        left, top, width, height = map(float, fields[2:6])
        rows.setdefault(frame, []).append((obj, left, top, width, height))
    return rows
