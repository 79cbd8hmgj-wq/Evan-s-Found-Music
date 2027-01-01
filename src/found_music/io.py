from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

from .models import Feedback, RatedTrack, Track


def read_tracks(path: str | Path) -> list[Track]:
    # Export items retain distinct catalog IDs/ISRCs while sharing a stable
    # exclusion identity where appropriate. Add their display credits as
    # aliases to the compatibility inventory, without adding duplicate Tracks.
    path = Path(path)
    export_aliases: dict[str, list[tuple[str, str]]] = defaultdict(list)
    if path.name == "library.csv":
        for name in ("library_export.csv", "library_updates.csv"):
            export_path = path.with_name(name)
            if export_path.is_file():
                with export_path.open(newline="", encoding="utf-8") as stream:
                    for item in csv.DictReader(stream):
                        export_aliases[item["record_id"]].append((item["title"], item["artist"]))
    with open(path, newline="", encoding="utf-8") as fh:
        rows = csv.DictReader(fh)
        return [
            Track(
                title=row["title"].strip(),
                artist=row["artist"].strip(),
                year=int(row["year"]) if row.get("year", "").strip() else None,
                genres=tuple(x.strip() for x in row.get("genres", "").split("|") if x.strip()),
                tags=tuple(x.strip() for x in row.get("tags", "").split("|") if x.strip()),
                identity_aliases=(
                    ((row["canonical_title"].strip(), row["canonical_artist"].strip()),)
                    if row.get("canonical_title", "").strip() and row.get("canonical_artist", "").strip()
                    else ()
                ) + tuple(export_aliases.get(row.get("record_id", ""), [])),
            )
            for row in rows
        ]


def read_feedback(path: str | Path) -> list[RatedTrack]:
    tracks = read_tracks(path)
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    return [RatedTrack(track, Feedback(row["feedback"].strip())) for track, row in zip(tracks, rows)]
