"""Extract one SoccerNet sequence from a public ZIP using HTTP byte ranges.

This avoids downloading the entire multi-gigabyte training archive. The script
requires a server that honors Range requests and keeps archive paths intact.
"""

from __future__ import annotations

import argparse
import io
import re
import zipfile
from pathlib import Path

import requests


DEFAULT_URL = "https://huggingface.co/datasets/SoccerNet/SN-Tracking-2023/resolve/main/train.zip"


class RemoteRangeReader(io.RawIOBase):
    def __init__(self, url: str, block_size: int = 4 * 1024 * 1024):
        self.session = requests.Session()
        head = self.session.head(url, allow_redirects=True, timeout=60)
        head.raise_for_status()
        self.url = head.url
        self.size = int(head.headers["Content-Length"])
        self.position = 0
        self.block_size = block_size
        self.cache: dict[int, bytes] = {}

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset: int, whence: int = io.SEEK_SET):
        if whence == io.SEEK_SET:
            position = offset
        elif whence == io.SEEK_CUR:
            position = self.position + offset
        elif whence == io.SEEK_END:
            position = self.size + offset
        else:
            raise ValueError("Invalid seek mode")
        if position < 0:
            raise ValueError("Negative seek")
        self.position = position
        return position

    def read(self, length: int = -1):
        if length < 0:
            length = self.size - self.position
        length = min(length, self.size - self.position)
        output = bytearray()
        while length:
            block = self.position // self.block_size
            if block not in self.cache:
                start = block * self.block_size
                end = min(start + self.block_size, self.size) - 1
                response = self.session.get(self.url, headers={"Range": f"bytes={start}-{end}"}, timeout=120)
                if response.status_code != 206:
                    raise RuntimeError(f"Server did not honor byte range: HTTP {response.status_code}")
                self.cache = {block: response.content}  # bound memory to one block
            within = self.position % self.block_size
            chunk = self.cache[block][within:within + length]
            if not chunk:
                raise IOError("Short range response")
            output.extend(chunk)
            self.position += len(chunk)
            length -= len(chunk)
        return bytes(output)


def extract_sequence(url: str, sequence_id: str, destination: Path, max_frames: int | None) -> int:
    if not re.fullmatch(r"SNMOT-\d+", sequence_id):
        raise ValueError("Sequence ID must look like SNMOT-060")
    reader = RemoteRangeReader(url)
    extracted = 0
    with zipfile.ZipFile(reader) as archive:
        matches = [name for name in archive.namelist() if f"/{sequence_id}/" in f"/{name}"]
        if not matches:
            raise ValueError(f"{sequence_id} not found in archive")
        for name in matches:
            if name.endswith("/"):
                continue
            relative = name.split(f"{sequence_id}/", 1)[1]
            if not relative or ".." in Path(relative).parts:
                raise ValueError(f"Unsafe archive path: {name}")
            if relative.startswith("img1/") and max_frames is not None:
                try:
                    fid = int(Path(relative).stem)
                except ValueError:
                    continue
                if fid > max_frames:
                    continue
            target = destination / sequence_id / relative
            if target.exists() and target.stat().st_size == archive.getinfo(name).file_size:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(name) as source, target.open("wb") as output:
                while chunk := source.read(1024 * 1024):
                    output.write(chunk)
            extracted += 1
            if extracted % 100 == 0:
                print(f"Extracted {extracted} files", flush=True)
    return extracted


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("sequence_id")
    parser.add_argument("--url", default=DEFAULT_URL)
    parser.add_argument("--destination", type=Path, default=Path("data"))
    parser.add_argument("--max-frames", type=int)
    args = parser.parse_args()
    print(f"Extracted {extract_sequence(args.url, args.sequence_id, args.destination, args.max_frames)} files")
