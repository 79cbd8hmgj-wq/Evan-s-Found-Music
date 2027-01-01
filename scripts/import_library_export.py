"""Import the first complete Apple Music CSV snapshot into the tracked catalog.

Keep source items, recording/edition exclusion identities, and historical feedback
separate. The original export contains private library IDs and is not committed.
Run once from the repository root; subsequent snapshots require reconciliation
against the already imported source table rather than duplicating records.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

from found_music.models import Track

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
# Explicitly reviewed display-title changes, not a fuzzy-match rule.
MANUAL_ALIASES = {
    "1440761570": 72,    # Get It Shawty (Main)
    "194024985": 128,    # Bump, Bump, Bump (B2K and P. Diddy)
    "1778548887": 281,   # censorship spelling
    "1811095484": 308,   # censorship spelling
}


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows, *, append=False, quote_all=False, fields=None):
    fields = fields or list(rows[0])
    with path.open("a" if append else "w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fields, lineterminator="\n",
                                quoting=csv.QUOTE_ALL if quote_all else csv.QUOTE_MINIMAL)
        if not append:
            writer.writeheader()
        writer.writerows(rows)


def slug(value):
    value = unicodedata.normalize("NFKD", value.lower().replace("$", "s").replace("’", "'"))
    return "".join(c for c in value if c.isascii() and c.isalnum())


def edition_title(value):
    value = re.sub(r"\s*[\[(](?:feat(?:uring)?\.?\s+|with\s+)[^\])]*[\])]", "", value, flags=re.I)
    value = re.sub(r"\s*[\[(](?:explicit|clean|amended|album version|lp version|remastered(?: \d+)?|\d{4} remaster(?:ed)?|greatest hits version|bonus track|radio (?:edit|version|mix)|edit)[\])]", "", value, flags=re.I)
    return slug(value)


def credit_keys(value):
    value = re.sub(r"\s+(?:feat\.?|featuring)\s+", " & ", value, flags=re.I)
    names = {slug(value), *map(slug, re.split(r"\s*(?:,|&|\band\b|\bx\b)\s*", value, flags=re.I))}
    names.discard("")
    for group in ({"diddy", "puffdaddy", "pdiddy"}, {"bigpunisher", "bigpun"}, {"jayz", "jaz"}):
        if names & group:
            names |= group
    return names


def edition_keys(title, artist):
    return {(edition_title(title), name) for name in credit_keys(artist)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--date", required=True)
    args = parser.parse_args()
    if (DATA / "library_export.csv").exists():
        raise SystemExit("An export already exists. Reconcile a new snapshot explicitly; do not append it blindly.")
    rows = read_csv(args.source)
    songs = [r for r in rows if r["Playlist name"] == "Library Songs"]
    favorite_ids = {r["Apple - id"] for r in rows if r["Playlist name"] == "Favorite Songs"}
    artists = [r["Track name"] for r in rows if r["Playlist name"] == "Library Artists"]
    source_ids = {r["Apple - id"] for r in songs}
    if not songs or len(source_ids) != len(songs) or not favorite_ids <= source_ids:
        raise SystemExit("Duplicate library IDs or favorites outside the song inventory; review input.")
    if len(rows) != len(songs) + len(artists) + len(favorite_ids):
        raise SystemExit("Unexpected source rows or duplicate favorite list items; review input.")
    if any(not s["Track name"] or not s["Artist name"] for s in songs):
        raise SystemExit("Song missing title or artist.")

    library = read_csv(DATA / "library.csv")
    audit = read_csv(DATA / "library_audit.csv")
    historical_ids = {int(r["record_id"]) for r in library}
    audit_by_id = {int(r["record_id"]): r for r in audit}
    by_id, by_engine, by_edition = defaultdict(set), defaultdict(set), defaultdict(set)
    for old in library:
        rid = int(old["record_id"])
        a = audit_by_id[rid]
        for catalog_id in re.findall(r"(?:[?&]i=|catalog_id=)(\d+)", a["metadata_source"]):
            by_id[catalog_id].add(rid)
        for r in (old, a):
            for k in Track(r["title"], r["artist"]).alias_keys:
                by_engine[k].add(rid)
            for k in edition_keys(r["title"], r["artist"]):
                by_edition[k].add(rid)

    # Group catalog items for recommendation exclusion, not recording-level
    # counting. Distinct ISRCs remain separate rows even when aliases overlap.
    parent = {s["Apple - id"]: s["Apple - id"] for s in songs}

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def union(i, j):
        a, b = root(i), root(j)
        if a != b:
            parent[b] = a

    group_key = {}
    matches = {}
    for s in songs:
        i, title, artist, isrc = (s[k] for k in ("Apple - id", "Track name", "Artist name", "ISRC"))
        engine = Track(title, artist).alias_keys
        for k in [("engine", k) for k in engine] + ([("isrc", isrc)] if isrc else []):
            if k in group_key:
                union(i, group_key[k])
            else:
                group_key[k] = i
        for method, hits in (
            ("catalog-id", by_id[i]),
            ("engine-alias", set().union(*(by_engine[k] for k in engine))),
            ("edition-normalized", set().union(*(by_edition[k] for k in edition_keys(title, artist)))),
            ("manual-display-alias", {MANUAL_ALIASES[i]} if i in MANUAL_ALIASES else set()),
        ):
            if hits:
                if len(hits) != 1:
                    raise SystemExit(f"Ambiguous legacy match for {artist} — {title}")
                matches[i] = (next(iter(hits)), method)
                break

    groups = defaultdict(list)
    for s in songs:
        groups[root(s["Apple - id"])].append(s)
    new_library, new_audit, linked = [], [], {}
    next_id = max(historical_ids) + 1
    for group in groups.values():
        old_ids = {matches[s["Apple - id"]][0] for s in group if s["Apple - id"] in matches}
        if len(old_ids) > 1:
            raise SystemExit("An export alias group links multiple historical identities; review manually.")
        isrcs = {s["ISRC"] for s in group if s["ISRC"]}
        ambiguous_recording = len(isrcs) > 1
        if old_ids:
            rid = next(iter(old_ids))
            status = "historical-linked"
        else:
            rid = next_id
            next_id += 1
            status = "new-export-identity"
            s = group[0]
            public_id = s["Apple - id"] if s["Apple - id"].isdigit() else ""
            source = f"Apple Music export {args.date}; " + (f"catalog_id={public_id}" if public_id else "local song (private ID omitted)")
            l = {"title": s["Track name"], "artist": s["Artist name"], "year": "", "genres": "",
                 "tags": f"library-export-{args.date}", "record_id": str(rid),
                 "canonical_title": "", "canonical_artist": ""}
            a = {"record_id": str(rid), "title": l["title"], "artist": l["artist"], "year": "",
                 "version": "", "genres": "", "tempo": "", "energy": "",
                 "musical_characteristics": "", "preference": "owned", "listening_frequency": "",
                 "audit_status": "export_identity_metadata_pending", "metadata_source": source,
                 "original_tags": l["tags"]}
            new_library.append(l)
            new_audit.append(a)
        for s in group:
            i = s["Apple - id"]
            method = matches[i][1] if i in matches else status
            if ambiguous_recording:
                method = "shared-exclusion-identity-distinct-isrc"
            linked[i] = (rid, method)

    export = []
    for n, s in enumerate(songs, 1):
        i = s["Apple - id"]
        rid, method = linked[i]
        export.append({
            "export_item_id": f"E{n:04d}", "record_id": rid,
            "title": s["Track name"], "artist": s["Artist name"], "album": s["Album"],
            "isrc": s["ISRC"], "catalog_id": i if i.isdigit() else "",
            "favorite_playlist": "1" if i in favorite_ids else "0",
            "match_method": method,
        })
    # The stable export item ID is local to this snapshot; no account-scoped ID
    # is written. Preserve all song rows including duplicate catalog editions.
    write_csv(DATA / "library_export.csv", export)
    write_csv(DATA / "library_export_artists.csv", [{"artist": a} for a in artists])
    write_csv(DATA / "library.csv", new_library, append=True)
    write_csv(DATA / "library_audit.csv", new_audit, append=True, quote_all=True)

    # Screen both the broad inventory and the researched queue against the
    # complete snapshot and preserve all removed rows/research evidence.
    catalog = {r["catalog_id"]: r for r in export if r["catalog_id"]}
    isrcs = defaultdict(list)
    engine, editions = defaultdict(list), defaultdict(list)
    for r in export:
        if r["isrc"]:
            isrcs[r["isrc"]].append(r)
        for k in Track(r["title"], r["artist"]).alias_keys:
            engine[k].append(r)
        for k in edition_keys(r["title"], r["artist"]):
            editions[k].append(r)
    candidate_rows = read_csv(DATA / "candidates.csv")
    prov_file = DATA / "catalog_replenishment_report.json"
    provenance = {(r["title"], r["artist"]): str(r["catalog_id"])
                  for r in json.loads(prov_file.read_text())["new_provenance"]} if prov_file.exists() else {}
    queue_file = DATA / "reviewed_candidates.json"
    queue = json.loads(queue_file.read_text())
    queue_by_key = {(r["inventory_title"], r["inventory_artist"]): r for r in queue["tracks"]}
    removed, retained, quarantine, removed_research = [], [], [], []
    for c in candidate_rows:
        key = c["title"], c["artist"]
        q = queue_by_key.get(key)
        hits = {}
        for k in Track(*key).alias_keys:
            for r in engine[k]:
                hits[r["export_item_id"]] = r
        for k in edition_keys(*key):
            for r in editions[k]:
                hits[r["export_item_id"]] = r
        for catalog_id in (provenance.get(key), q["catalog_id"] if q else None):
            if catalog_id in catalog:
                r = catalog[catalog_id]
                hits[r["export_item_id"]] = r
        if q:
            for r in isrcs[q["isrc"]]:
                hits[r["export_item_id"]] = r
        if not hits:
            retained.append(c)
            continue
        r = next(iter(hits.values()))
        removed.append({"candidate": c, "matched_export_item_ids": sorted(hits),
                        "matched_record_ids": sorted({x["record_id"] for x in hits.values()}),
                        "reason": "complete-library-export-overlap"})
        quarantine.append({"requested_title": c["title"], "requested_artist": c["artist"],
                           "matched_title": r["title"], "matched_artist": r["artist"],
                           "year": c["year"], "reason": "complete-library-export-overlap"})
        if q:
            removed_research.append({"research": q, "matched_export_item_ids": sorted(hits)})
    write_csv(DATA / "candidates.csv", retained)
    if quarantine:
        write_csv(DATA / "candidate_quarantine.csv", quarantine, append=True)
    removed_keys = {(r["candidate"]["title"], r["candidate"]["artist"]) for r in removed}
    queue["tracks"] = [r for r in queue["tracks"]
                       if (r["inventory_title"], r["inventory_artist"]) not in removed_keys]
    queue["export_rescreen_date"] = args.date
    queue["limitations"].append("Complete library export supersedes earlier exact catalog inLibrary flags; removed overlaps are preserved in the export reconciliation report.")
    queue_file.write_text(json.dumps(queue, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    current_ids = {r["record_id"] for r in export}
    report = {
        "schema_version": 1, "snapshot_date": args.date,
        "source_sha256": hashlib.sha256(args.source.read_bytes()).hexdigest(),
        "source_rows": len(rows), "song_rows": len(songs), "favorite_playlist_rows": len(favorite_ids),
        "artist_rows": len(artists), "private_song_ids_omitted": sum(not i.isdigit() for i in source_ids),
        "private_artist_ids_omitted": len(artists), "legacy_identity_count": len(historical_ids),
        "legacy_current_identities": len(historical_ids & current_ids),
        "legacy_only_ids": sorted(historical_ids - current_ids),
        "new_exclusion_identities": len(new_library), "current_exclusion_identities": len(current_ids),
        "historical_and_current_exclusion_identities": len(historical_ids | current_ids),
        "match_method_counts": dict(Counter(r["match_method"] for r in export)),
        "candidate_count_before_export": len(candidate_rows), "candidate_count_after_export": len(retained),
        "removed_candidates": removed, "removed_research": removed_research,
        "reviewed_count_after_export": len(queue["tracks"]),
        "limitations": [
            "Library Songs rows are the authoritative current inventory; Type=Favorite on those rows is an exporter category, not an independent preference rating.",
            "Favorite Songs is a separate explicit playlist membership snapshot; it is not inserted as synthetic historical recommendation feedback.",
            "Legacy-only identities remain exclusions and historical evidence, not current ownership assertions.",
            "ISRC duplicates and overlapping aliases can share an exclusion identity; all exact source items and distinct ISRCs remain preserved. Shared identities are not proof of identical recordings.",
            "The raw export supplied no year, genre or acoustic fields. New owned identities leave those unknown.",
            "Account-scoped artist and local-song IDs are omitted; only public numeric catalog IDs are stored.",
        ],
    }
    (DATA / "library_export_reconciliation.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k not in {"removed_candidates","removed_research","limitations"}}, indent=2))


if __name__ == "__main__":
    main()
