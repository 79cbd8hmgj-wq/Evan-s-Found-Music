"""Retrieve public catalog metadata by exact exported numeric song ID.

No preview, audio, lyric, artwork, account-scoped ID, or private library endpoint
is accessed. The source export remains authoritative for membership and titles.
"""
from __future__ import annotations

import argparse
import base64
import csv
import gzip
import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

FIELDS = ("catalog_id", "catalog_title", "catalog_artist", "catalog_album",
          "catalog_release_date", "catalog_genre", "duration_ms", "catalog_artist_id")


def lookup(ids, pause):
    url = "https://itunes.apple.com/lookup?" + urllib.parse.urlencode({
        "id": ",".join(ids), "country": "us", "entity": "song"
    })
    for attempt in range(3):
        try:
            with urllib.request.urlopen(
                urllib.request.Request(url, headers={"User-Agent": "FoundMusic/1.0 (catalog metadata)"}),
                timeout=30,
            ) as response:
                data = json.load(response)
            time.sleep(pause)
            return data.get("results", []), None
        except (urllib.error.URLError, ValueError, TimeoutError) as error:
            time.sleep(max(pause, 7 * (attempt + 1)))
            message = f"{type(error).__name__}: {error}"
    return [], message


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("data/library_export.csv"))
    parser.add_argument("--output", type=Path, default=Path("data/library_catalog_metadata.csv"))
    parser.add_argument("--report", type=Path, default=Path("data/library_catalog_metadata_report.json"))
    parser.add_argument("--batch-size", type=int, default=60)
    parser.add_argument("--pause", type=float, default=3.2)
    parser.add_argument("--print-transport", action="store_true")
    args = parser.parse_args()
    with args.source.open(newline="", encoding="utf-8") as stream:
        ids = sorted({row["catalog_id"] for row in csv.DictReader(stream)
                      if row["catalog_id"].isascii() and row["catalog_id"].isdigit()}, key=int)
    if not 1 <= args.batch_size <= 100 or args.pause < 3:
        raise SystemExit("Use 1–100 IDs and at least a three-second pause.")
    requested = set(ids)
    results = {}
    errors = []
    for start in range(0, len(ids), args.batch_size):
        chunk = ids[start:start + args.batch_size]
        response, error = lookup(chunk, args.pause)
        if error:
            errors.append({"batch_start": start, "count": len(chunk), "error": error})
        chunk_ids = set(chunk)
        for item in response:
            catalog_id = str(item.get("trackId", ""))
            if catalog_id not in chunk_ids or item.get("kind") != "song":
                continue
            results[catalog_id] = {
                "catalog_id": catalog_id, "catalog_title": item.get("trackName", ""),
                "catalog_artist": item.get("artistName", ""), "catalog_album": item.get("collectionName", ""),
                "catalog_release_date": item.get("releaseDate", "").split("T")[0],
                "catalog_genre": item.get("primaryGenreName", ""),
                "duration_ms": item.get("trackTimeMillis", ""),
                "catalog_artist_id": item.get("artistId", ""),
            }
        print(f"Lookup {start + len(chunk)}/{len(ids)}: {len(results)} exact song IDs resolved", flush=True)
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(results[i] for i in ids if i in results)
    report = {
        "schema_version": 1, "source_sha256": hashlib.sha256(args.source.read_bytes()).hexdigest(),
        "metadata_sha256": hashlib.sha256(args.output.read_bytes()).hexdigest(),
        "source": "Apple iTunes Store Search API exact-ID lookup, US storefront",
        "requested_public_ids": len(ids), "resolved_exact_song_ids": len(results),
        "unresolved_ids": sorted(requested - results.keys(), key=int), "request_errors": errors,
        "limitations": ["Catalog release dates may represent an edition, not the first recording release.",
                        "Catalog genre is a single store taxonomy, not musical characteristics.",
                        "Only exact numeric song IDs were accepted; no alternate catalog matches inferred."],
    }
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Exact metadata coverage: {len(results)}/{len(ids)}")
    # Small text-only public-metadata transport for audit/retrieval through the
    # repository's workflow logs. The artifact remains the authoritative output.
    if args.print_transport:
        for path in (args.output, args.report):
            payload = base64.b64encode(gzip.compress(path.read_bytes(), mtime=0)).decode("ascii")
            for offset in range(0, len(payload), 8000):
                print(f"CATALOG_EXPORT {path.name} {offset // 8000:04d} {payload[offset:offset+8000]}")
    if not results:
        raise SystemExit("No exact catalog IDs resolved; not a successful enrichment.")


if __name__ == "__main__":
    main()
