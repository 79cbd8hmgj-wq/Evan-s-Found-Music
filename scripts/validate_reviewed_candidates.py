"""Validate the unissued research queue against current tracked evidence."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from found_music.io import read_feedback, read_tracks
from found_music.models import history_key_set, library_key_set

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def read_csv(name):
    with (DATA / name).open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def main():
    document = json.loads((DATA / "reviewed_candidates.json").read_text(encoding="utf-8"))
    if document["status"] != "unissued-candidate-research":
        raise SystemExit("Unexpected queue status")
    tracks = document["tracks"]
    inventory_rows = read_csv("candidates.csv")
    inventory = {(r["title"], r["artist"], int(r["year"])): t
                 for r, t in zip(inventory_rows, read_tracks(DATA / "candidates.csv"))}
    owned = library_key_set(read_tracks(DATA / "library.csv"))
    history = history_key_set(read_feedback(DATA / "feedback.csv"))
    served = library_key_set(read_tracks(DATA / "seen_recommendations.csv"))
    audit_ids = {int(r["record_id"]) for r in read_csv("library_audit.csv")}
    quarantine = {(r["requested_title"], r["requested_artist"])
                  for r in read_csv("candidate_quarantine.csv")}
    export_rows = read_csv("library_export.csv") if (DATA / "library_export.csv").is_file() else []
    if (DATA / "library_updates.csv").is_file():
        export_rows += read_csv("library_updates.csv")
    export_ids = {r["catalog_id"] for r in export_rows if r["catalog_id"]}
    export_isrcs = {r["isrc"] for r in export_rows if r["isrc"]}
    checked_ids, checked_isrcs, checked_keys = set(), set(), set()
    errors = []

    for row in tracks:
        key = row["inventory_title"], row["inventory_artist"], row["inventory_year"]
        label = f"{key[1]} — {key[0]}"
        track = inventory.get(key)
        if track is None:
            errors.append(f"Research row is missing from current candidate inventory: {label}")
        elif track.alias_keys & (owned | history | served):
            errors.append(f"Research row overlaps known history: {label}")
        elif track.alias_keys & checked_keys:
            errors.append(f"Duplicate inventory aliases: {label}")
        if track is not None:
            checked_keys.update(track.alias_keys)
        if key[:2] in quarantine:
            errors.append(f"Research row directly matches a quarantine request: {label}")
        if not 1989 <= key[2] <= 2016:
            errors.append(f"Research row outside eligibility window: {label}")
        if row["catalog_id"] in export_ids or row["isrc"] in export_isrcs:
            errors.append(f"Research row overlaps complete export ID/ISRC: {label}")
        if row["in_library_at_lookup"] is not False:
            errors.append(f"Research row was owned or its ownership was unknown at lookup: {label}")
        if not row["catalog_id"] or row["catalog_id"] in checked_ids:
            errors.append(f"Missing or duplicate catalog ID: {label}")
        if not row["isrc"] or row["isrc"] in checked_isrcs:
            errors.append(f"Missing or duplicate ISRC: {label}")
        checked_ids.add(row["catalog_id"])
        checked_isrcs.add(row["isrc"])
        if not row["anchor_record_ids"] or not set(row["anchor_record_ids"]) <= audit_ids:
            errors.append(f"Missing or unknown owned anchor: {label}")
        if not row["fit_hypothesis"] or not row["taste_lane"]:
            errors.append(f"Missing fit hypothesis: {label}")
        if row["sound_descriptors"] and (
            row["evidence_level"] != "catalog-plus-text-sound-source"
            or not row["evidence_sources"]
            or not all(source["url"].startswith("https://") and source["claim"]
                       for source in row["evidence_sources"])
        ):
            errors.append(f"Sound descriptors lack source evidence: {label}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Validated {len(tracks)} unissued research candidates against current inventory and history.")


if __name__ == "__main__":
    main()
