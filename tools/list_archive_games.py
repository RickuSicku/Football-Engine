"""List game IDs and sequences in the public SoccerNet tracking archive."""

import configparser
import io
import re
import zipfile

from extract_remote_sequence import DEFAULT_URL, RemoteRangeReader


with zipfile.ZipFile(RemoteRangeReader(DEFAULT_URL)) as archive:
    for name in archive.namelist():
        match = re.search(r"(SNMOT-[0-9]+)/gameinfo\.ini$", name)
        if not match:
            continue
        config = configparser.ConfigParser(interpolation=None)
        config.read_file(io.TextIOWrapper(archive.open(name), encoding="utf-8-sig"))
        print(match.group(1), config.get("Sequence", "gameID"), config.get("Sequence", "actionClass"))
