"""Rebuild the catalog summary from the tracked source tables."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from found_music.io import read_feedback, read_tracks
from found_music.models import history_key_set, library_key_set, normalize_key


ROOT = Path(__file__).resolve().parents[1]
PREFERRED = {"favorite", "star"}
POSITIVE = PREFERRED | {"added"}
SOURCES = (
    "library.csv", "library_audit.csv", "feedback.csv", "feedback_duplicate_archive.csv",
    "seen_recommendations.csv", "candidates.csv", "historical_rounds.csv",
)


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def counts(values):
    return dict(sorted(Counter(values).items(), key=lambda item: (-item[1], item[0])))


def key(row):
    return normalize_key(row["artist"], row["title"])


def tokens(value):
    return {v.strip().lower() for v in value.split("|") if v.strip()}


def coverage(rows, fields):
    return {f: {"known": sum(bool(r[f].strip()) for r in rows), "total": len(rows)}
            for f in fields}


def compare_tokens(rows, field):
    """Compare preferred tracks with ordinary owned tracks; added is separate."""
    groups = {
        "preferred": [r for r in rows if r["preference"] in PREFERRED],
        "added": [r for r in rows if r["preference"] == "added"],
        "owned": [r for r in rows if r["preference"] == "owned"],
    }
    eligible = {g: [tokens(r[field]) for r in records if r[field].strip()]
                for g, records in groups.items()}
    totals = {g: len(records) for g, records in eligible.items()}
    tally = {g: Counter(t for record in records for t in record) for g, records in eligible.items()}
    output = []
    for token in sorted(set().union(*(c.keys() for c in tally.values()))):
        entry = {"token": token}
        for g in groups:
            entry[g] = tally[g][token]
            entry[g + "_rate"] = round(tally[g][token] / totals[g], 4) if totals[g] else None
        preferred_rate, owned_rate = entry["preferred_rate"], entry["owned_rate"]
        entry["preferred_vs_owned_lift"] = (
            round(preferred_rate / owned_rate, 3)
            if preferred_rate is not None and owned_rate else None
        )
        output.append(entry)
    # Frequency first; lift for rare tokens is descriptive and unstable.
    output.sort(key=lambda r: (-r["preferred"], -r["owned"], r["token"]))
    return {"nonblank_group_sizes": totals, "tokens": output}



def export_summary(data, audit, errors):
    """Current snapshot counts; historical preferences remain separate."""
    source = data / "library_export.csv"
    if not source.exists():
        return None
    snapshot = read_csv(source)
    updates = read_csv(data / "library_updates.csv") if (data / "library_updates.csv").exists() else []
    items = snapshot + updates
    artist_rows = read_csv(data / "library_export_artists.csv")
    reconciliation = json.loads((data / "library_export_reconciliation.json").read_text(encoding="utf-8"))
    audit_by_id = {r["record_id"]: r for r in audit}
    groups = defaultdict(list)
    item_ids = set()
    catalog_ids = set()
    isrc_groups = defaultdict(list)
    for item in items:
        if item["export_item_id"] in item_ids:
            errors.append(f"Duplicate export item ID: {item['export_item_id']}")
        item_ids.add(item["export_item_id"])
        if not item["title"] or not item["artist"]:
            errors.append(f"Missing export title/artist: {item['export_item_id']}")
        if item["record_id"] not in audit_by_id:
            errors.append(f"Unknown export record ID: {item['record_id']}")
        if item["favorite_playlist"] not in {"0", "1"}:
            errors.append(f"Invalid playlist favorite flag: {item['export_item_id']}")
        catalog_id = item["catalog_id"]
        if catalog_id:
            if not catalog_id.isdecimal() or catalog_id in catalog_ids:
                errors.append(f"Duplicate or nonpublic-format catalog ID: {item['export_item_id']}")
            catalog_ids.add(catalog_id)
        if item["isrc"]:
            isrc_groups[item["isrc"]].append(item)
        groups[item["record_id"]].append(item)
    for isrc, entries in isrc_groups.items():
        if len({x["record_id"] for x in entries}) > 1:
            errors.append(f"ISRC linked to multiple exclusion identities: {isrc}")
    current = set(groups)
    absent = set(audit_by_id) - current
    favorites = sum(x["favorite_playlist"] == "1" for x in items)
    if len(snapshot) != reconciliation["song_rows"] or sum(x["favorite_playlist"] == "1" for x in snapshot) != reconciliation["favorite_playlist_rows"]:
        errors.append("Export item/favorite totals do not match provenance report")
    if len(artist_rows) != reconciliation["artist_rows"]:
        errors.append("Export artist-list count does not match provenance report")
    if len({x["record_id"] for x in snapshot}) != reconciliation["current_exclusion_identities"]:
        errors.append("Export exclusion count differs from reconciliation")
    if sorted(map(int, absent)) != reconciliation["legacy_only_ids"]:
        errors.append("Historical-only records differ from reconciliation")
    # Preserve exact catalog item counts; compare musical annotations at the
    # exclusion-identity level only where compatible ISRC evidence permits.
    comparison = []
    for rid, entries in groups.items():
        if rid not in audit_by_id:
            continue
        a = dict(audit_by_id[rid])
        a["preference"] = "star" if any(x["favorite_playlist"] == "1" for x in entries) else "owned"
        if len({x["isrc"] for x in entries if x["isrc"]}) > 1:
            for field in ("year", "genres", "tempo", "energy", "musical_characteristics"):
                a[field] = ""
        comparison.append(a)
    credit_counts = defaultdict(Counter)
    for item in items:
        credit_counts[item["artist"]]["items"] += 1
        credit_counts[item["artist"]]["favorite_items"] += item["favorite_playlist"] == "1"
    ranked = sorted(
        ({"artist": artist, "items": c["items"], "favorite_items": c["favorite_items"],
          "favorite_rate": round(c["favorite_items"] / c["items"], 4)}
         for artist, c in credit_counts.items()),
        key=lambda row: (-row["items"], -row["favorite_items"], row["artist"]),
    )
    return {
        "snapshot_date": reconciliation["snapshot_date"],
        "current_library_items": len(items),
        "post_export_confirmed_additions": len(updates),
        "favorite_playlist_items": favorites,
        "nonfavorite_playlist_items": len(items) - favorites,
        "listed_artist_names": len(artist_rows),
        "distinct_display_song_credits": len(credit_counts),
        "public_catalog_ids": len(catalog_ids),
        "private_local_song_ids_omitted": len(items) - len(catalog_ids),
        "items_with_isrc": sum(bool(x["isrc"]) for x in items),
        "unique_nonblank_isrcs": len(isrc_groups),
        "isrc_grouped_items_including_missing_as_separate": len(isrc_groups) + sum(not x["isrc"] for x in items),
        "duplicate_isrc_groups": sum(len(v) > 1 for v in isrc_groups.values()),
        "current_exclusion_identities": len(current),
        "historical_only_exclusion_identities": len(absent),
        "playlist_favorite_exclusion_identities": sum(a["preference"] == "star" for a in comparison),
        "historical_and_current_exclusion_identities": len(audit),
        "top_display_artist_credits": ranked[:40],
        "top_favorite_playlist_artist_credits": sorted(ranked, key=lambda r: (-r["favorite_items"], -r["items"], r["artist"]))[:40],
        "match_method_counts": counts(r["match_method"] for r in items),
        "linked_annotation_coverage": coverage(comparison, ("year", "genres", "tempo", "energy", "musical_characteristics")),
        "playlist_genre_comparison": compare_tokens(comparison, "genres"),
        "playlist_descriptor_comparison": compare_tokens(comparison, "musical_characteristics"),
        "limitations": [
            "Favorite Songs playlist membership is separate from historical rating tiers; nonmembership is not dislike.",
            "Catalog item count is exact for this export. ISRC-grouped count is not proof of unique songs where codes are absent or editions differ.",
            "Source export includes no release dates, genres or audio features. Annotation comparisons use only existing linked metadata, with multi-ISRC groups excluded from transfer.",
            "Historical-only records are retained for exclusions and feedback but not counted as current library items.",
        ],
    }


def build_report(root=ROOT):
    data = root / "data"
    rows = {name: read_csv(data / name) for name in SOURCES}
    library, audit = rows["library.csv"], rows["library_audit.csv"]
    feedback, seen, candidates = (rows[n] for n in (
        "feedback.csv", "seen_recommendations.csv", "candidates.csv"))
    errors = []
    lib_ids = [r["record_id"] for r in library]
    audit_ids = [r["record_id"] for r in audit]
    if any(not i.isdecimal() or int(i) < 1 for i in lib_ids + audit_ids):
        errors.append("Record IDs must be positive integers")
    if len(set(lib_ids)) != len(lib_ids) or len(set(audit_ids)) != len(audit_ids):
        errors.append("Duplicate library or audit record ID")
    if set(lib_ids) != set(audit_ids):
        errors.append("Library and audit ID sets differ")
    if len({key(r) for r in library}) != len(library):
        errors.append("Duplicate normalized library identity")
    if len({key(r) for r in audit}) != len(audit):
        errors.append("Duplicate normalized audit identity")
    if len({tuple(r.items()) for r in feedback}) != len(feedback):
        errors.append("Exact duplicate feedback rows remain")

    by_id = {r["record_id"]: r for r in audit}
    conflicts = []
    aliases = []
    for row in library:
        a = by_id.get(row["record_id"])
        if not a:
            continue
        if key(row) != key(a):
            alias = {"title": row["canonical_title"], "artist": row["canonical_artist"]}
            if not all(alias.values()) or key(alias) != key(a):
                errors.append(f"Missing or incorrect audit alias for ID {row['record_id']}")
            aliases.append(row["record_id"])
        for field in ("year",):
            if row[field] and a[field] and row[field] != a[field]:
                conflicts.append({"record_id": row["record_id"], "title": a["title"],
                                  "artist": a["artist"], "field": field,
                                  "library": row[field], "audit": a[field]})

    library_tracks = read_tracks(data / "library.csv")
    known_library_keys = library_key_set(library_tracks)
    id_by_alias = defaultdict(set)
    for row, track in zip(library, library_tracks):
        for alias in track.alias_keys:
            id_by_alias[alias].add(row["record_id"])
    for alias, ids in id_by_alias.items():
        if len(ids) > 1:
            errors.append(f"Overlapping owned identity alias: {alias}")
    history = read_feedback(data / "feedback.csv")
    seen_tracks = read_tracks(data / "seen_recommendations.csv")
    candidate_tracks = read_tracks(data / "candidates.csv")
    history_keys = history_key_set(history)
    seen_keys = library_key_set(seen_tracks)
    matched_preferences = set()
    for rated in history:
        if rated.feedback.value not in POSITIVE:
            continue
        ids = set().union(*(id_by_alias[alias] for alias in rated.track.alias_keys))
        if len(ids) != 1:
            errors.append(f"Positive feedback lacks unique owned record: {rated.track.artist} — {rated.track.title}")
            continue
        record_id = next(iter(ids))
        matched_preferences.add(record_id)
        if by_id.get(record_id, {}).get("preference") != rated.feedback.value:
            errors.append(f"Feedback and audit preference disagree for ID {record_id}")
    for row in audit:
        if row["preference"] in POSITIVE and row["record_id"] not in matched_preferences:
            errors.append(f"Audit preference lacks positive feedback for ID {row['record_id']}")
    occupied = known_library_keys | history_keys | seen_keys
    eligible_seen = set()
    for track in candidate_tracks:
        if track.year is None or not 1989 <= track.year <= 2016:
            errors.append(f"Candidate outside discovery window: {track.artist} — {track.title}")
        if track.alias_keys & occupied:
            errors.append(f"Candidate overlaps known history: {track.artist} — {track.title}")
        if track.alias_keys & eligible_seen:
            errors.append(f"Candidate overlaps another candidate: {track.artist} — {track.title}")
        eligible_seen.update(track.alias_keys)

    artists = defaultdict(Counter)
    for r in audit:
        artists[r["artist"]][r["preference"]] += 1
    artists_ranked = sorted(
        ({"artist": artist, "tracks": sum(c.values()), "preferred": sum(c[p] for p in PREFERRED),
          "added": c["added"]} for artist, c in artists.items()),
        key=lambda r: (-r["tracks"], -r["preferred"], r["artist"]),
    )
    era_groups = defaultdict(Counter)
    for r in audit:
        era = str(int(r["year"]) // 5 * 5) if r["year"].isdecimal() else "unknown"
        era_groups[era][r["preference"]] += 1

    current_export = export_summary(data, audit, errors)
    source_names = SOURCES + (
        ("library_export.csv", "library_export_artists.csv", "library_export_reconciliation.json")
        if current_export is not None else ()
    ) + (("library_updates.csv",) if (data / "library_updates.csv").exists() else ())
    return {
        "schema_version": 2 if current_export is not None else 1,
        "source_sha256": {name: hashlib.sha256((data / name).read_bytes()).hexdigest() for name in source_names},
        "counts": {
            "owned_tracks": current_export["current_library_items"] if current_export is not None else len(library),
            "exclusion_identities": len(library), "audit_tracks": len(audit),
            "distinct_display_artist_credits": current_export["distinct_display_song_credits"] if current_export is not None else len(artists),
            "exclusion_identity_display_credits": len(artists), "preference": counts(r["preference"] for r in audit),
            "feedback_rows": len(feedback), "feedback_outcomes": counts(r["feedback"] for r in feedback),
            "archived_exact_feedback_repeats": len(rows["feedback_duplicate_archive.csv"]),
            "served_rows": len(seen), "distinct_served_normalized_keys": len({key(r) for r in seen}),
            "served_batches": len({r["batch_id"] for r in seen}), "eligible_candidates": len(candidates),
            "historical_outcome_rows": len(rows["historical_rounds.csv"]),
        },
        "current_export": current_export,
        "metadata_coverage": {
            "library": coverage(library, ("year", "genres", "tags")),
            "audit": coverage(audit, ("year", "genres", "tempo", "energy", "musical_characteristics",
                                      "metadata_source", "listening_frequency")),
            "audit_statuses": counts(r["audit_status"] for r in audit),
        },
        "identity": {"additional_exclusion_alias_record_ids": aliases,
                     "metadata_conflicts_for_review": conflicts},
        "top_display_artists": artists_ranked[:30],
        "five_year_eras_by_preference": {k: dict(v) for k, v in sorted(era_groups.items())},
        "genre_comparison": compare_tokens(audit, "genres"),
        "descriptor_comparison": compare_tokens(audit, "musical_characteristics"),
        "tempo_comparison": compare_tokens(audit, "tempo"),
        "energy_comparison": compare_tokens(audit, "energy"),
        "validation_errors": errors,
        "limitations": [
            "The current export is a dated snapshot, not a live Apple Music account; historical and present exclusions coexist in the compatibility tables.",
            "Artist credit strings are display credits, not verified person-level artist identities.",
            "Genres can overlap; audit descriptors and some dates are provisional.",
            "Non-additions/skips do not establish dislike; ordinary ownership is a comparison group, not a negative rating.",
            "Preference associations are descriptive, not prediction accuracy or acoustic measurements.",
            "Candidate eligibility retains the independent 1989–2016 discovery window.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write reproducible JSON instead of printing it")
    args = parser.parse_args()
    report = build_report()
    if report["validation_errors"]:
        raise SystemExit("\n".join(report["validation_errors"]))
    content = json.dumps(report, indent=2, ensure_ascii=False, sort_keys=False) + "\n"
    if args.output:
        args.output.write_text(content, encoding="utf-8")
    else:
        print(content, end="")


if __name__ == "__main__":
    main()
