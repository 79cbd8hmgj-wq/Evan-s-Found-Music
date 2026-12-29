"""Build reproducible full-library taste evidence from the complete song export.

Use catalog items for ownership and display-credit statistics, ISRC groups for
musical comparisons, and independently preserve historical ratings. A missing
ISRC remains its own item; overlapping exclusion aliases are not assumed to be
identical recordings.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data"
REQUIRED = ("library_export.csv", "library_audit.csv", "feedback.csv",
            "seen_recommendations.csv", "library_export_artists.csv")
META = "library_catalog_metadata.csv"
META_REPORT = "library_catalog_metadata_report.json"


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def ratio(n, d):
    return round(n / d, 4) if d else None


def facets(value):
    return {x.strip().lower() for x in value.split("|") if x.strip()}


def grouped(rows, key):
    out = defaultdict(list)
    for row in rows:
        out[key(row)].append(row)
    return out


def feature_comparison(rows, field):
    groups = {flag: [r for r in rows if r["favorite_playlist"] == flag and r[field]]
              for flag in ("1", "0")}
    totals = {flag: len(v) for flag, v in groups.items()}
    counts = {flag: Counter(t for r in rs for t in facets(r[field])) for flag, rs in groups.items()}
    out = []
    for token in set(counts["1"]) | set(counts["0"]):
        a, b = counts["1"][token], counts["0"][token]
        ar, br = ratio(a, totals["1"]), ratio(b, totals["0"])
        out.append({"feature": token, "favorite_count": a, "other_count": b,
                    "favorite_rate": ar, "other_rate": br,
                    "favorite_vs_other_lift": round(ar/br, 3) if ar is not None and br else None})
    return {"favorite_known": totals["1"], "other_known": totals["0"],
            "features": sorted(out, key=lambda r: (-r["favorite_count"], -r["other_count"], r["feature"]))}


def combination_comparison(rows):
    groups = {flag: [facets(r["descriptors"]) for r in rows
                     if r["favorite_playlist"] == flag and r["descriptors"]] for flag in ("1", "0")}
    def melody(t): return bool(t & {"melodic-hook", "rap-and-sung-hook"})
    def groove(t): return bool(t & {"smooth", "bouncy", "syncopated"})
    tests = {
        "melody": melody, "groove": groove,
        "melody_and_groove": lambda t: melody(t) and groove(t),
        "rap_and_sung_hook_and_groove": lambda t: "rap-and-sung-hook" in t and groove(t),
        "melodic_hook_and_rap_and_sung_hook": lambda t: {"melodic-hook", "rap-and-sung-hook"} <= t,
    }
    result = {}
    for name, predicate in tests.items():
        a, b = (sum(predicate(t) for t in groups[flag]) for flag in ("1", "0"))
        an, bn = len(groups["1"]), len(groups["0"])
        ar, br = ratio(a, an), ratio(b, bn)
        result[name] = {"favorite_count": a, "favorite_known": an, "favorite_rate": ar,
                        "other_count": b, "other_known": bn, "other_rate": br,
                        "favorite_vs_other_lift": round(ar/br, 3) if ar is not None and br else None}
    return result


def era(year):
    if not year: return "unknown"
    y = int(year)
    if y < 1989: return "before 1989"
    if y <= 1994: return "1989–1994"
    if y <= 1999: return "1995–1999"
    if y <= 2004: return "2000–2004"
    if y <= 2009: return "2005–2009"
    if y <= 2014: return "2010–2014"
    if y <= 2016: return "2015–2016"
    if y <= 2019: return "2017–2019"
    if y <= 2024: return "2020–2024"
    return "2025+"


def genre_family(label):
    if not label:
        return "unknown"
    if label in {"Hip-Hop/Rap", "Hip-Hop", "Rap", "East Coast Rap", "Dirty South",
                 "Alternative Rap", "Hardcore Rap", "West Coast Rap"}:
        return "Hip-hop/rap"
    if label in {"R&B/Soul", "Contemporary R&B"}:
        return "R&B/soul"
    if label in {"Dance", "Electronic", "Electronica", "House"}:
        return "Dance/electronic"
    if label in {"Alternative", "Rock", "Hard Rock"}:
        return "Alternative/rock"
    return label


def eligibility_context(year):
    if not year:
        return "year unknown"
    return "1989–2016 discovery window" if 1989 <= int(year) <= 2016 else "outside discovery window"


def bucket_comparison(rows, key):
    out = []
    for label, records in grouped(rows, key).items():
        n = len(records)
        f = sum(r["favorite_playlist"] == "1" for r in records)
        out.append({"label": label, "items": n, "favorite_items": f,
                    "other_items": n-f, "favorite_share": ratio(f,n)})
    return sorted(out, key=lambda r: (-r["items"], -r["favorite_items"], r["label"]))


def source_for_group(group, audit_by_id, ambiguous_ids, metadata):
    # Favorite source item first; all exact source rows remain linked.
    group = sorted(group, key=lambda r: (r["favorite_playlist"] != "1", r["export_item_id"]))
    representative = group[0]
    matched = next((r for r in group if r["catalog_id"] in metadata), None)
    m = metadata.get(matched["catalog_id"], {}) if matched else {}
    rids = {r["record_id"] for r in group}
    # Do not transfer prior sonic attributes across an ambiguous exclusion
    # family with multiple distinct recording codes.
    rid = next(iter(rids)) if len(rids) == 1 else ""
    audit = audit_by_id.get(rid, {}) if rid and rid not in ambiguous_ids else {}
    audited_year = audit.get("year", "") if audit.get("year", "").isdigit() else ""
    catalog_date = m.get("catalog_release_date", "")
    catalog_year = catalog_date[:4] if re.fullmatch(r"\d{4}-\d{2}-\d{2}", catalog_date) else ""
    year = audited_year or catalog_year
    year_basis = "prior-audit-year" if audited_year else ("catalog-edition-date-proxy" if catalog_year else "unknown")
    return {
        "recording_group_id": ("ISRC:" + representative["isrc"]) if representative["isrc"] else ("ITEM:" + representative["export_item_id"]),
        "source_item_count": len(group), "export_item_ids": "|".join(sorted(r["export_item_id"] for r in group)),
        "catalog_ids": "|".join(sorted({r["catalog_id"] for r in group if r["catalog_id"]})),
        "title": representative["title"], "artist": representative["artist"], "album": representative["album"],
        "favorite_playlist": "1" if any(r["favorite_playlist"] == "1" for r in group) else "0",
        "audit_record_id": rid, "historical_preference": audit.get("preference", ""),
        "metadata_catalog_id": m.get("catalog_id", ""),
        "catalog_title": m.get("catalog_title", ""), "catalog_artist": m.get("catalog_artist", ""),
        "catalog_artist_id": m.get("catalog_artist_id", ""), "catalog_release_date": catalog_date,
        "catalog_genre": m.get("catalog_genre", ""), "duration_ms": m.get("duration_ms", ""),
        "release_year_proxy": year, "release_year_basis": year_basis, "prior_audit_year": audited_year,
        "audit_genres": audit.get("genres", ""), "descriptors": audit.get("musical_characteristics", ""),
        "tempo": audit.get("tempo", ""), "energy": audit.get("energy", ""),
        "annotation_status": audit.get("audit_status", "") if audit else "no-safe-annotation-transfer",
    }


def build(data, feature_output, profile_output):
    snapshot = read_csv(data / "library_export.csv")
    updates = read_csv(data / "library_updates.csv") if (data / "library_updates.csv").exists() else []
    items = snapshot + updates
    audits = read_csv(data / "library_audit.csv")
    audit_by_id = {x["record_id"]: x for x in audits}
    if len({r["export_item_id"] for r in items}) != len(items):
        raise ValueError("Duplicate source item ID")
    if any(r["record_id"] not in audit_by_id or r["favorite_playlist"] not in {"0","1"} for r in items):
        raise ValueError("Invalid audit relation or preference flag")
    metadata = {}
    source_names = list(REQUIRED)
    if (data / META).exists():
        report = json.loads((data / META_REPORT).read_text(encoding="utf-8"))
        if report["source_sha256"] != hash_file(data / "library_export.csv") or report["metadata_sha256"] != hash_file(data / META):
            raise ValueError("Metadata snapshot does not match input or report")
        for m in read_csv(data / META):
            if not m["catalog_id"].isdigit() or m["catalog_id"] in metadata:
                raise ValueError("Invalid or duplicate catalog ID")
            metadata[m["catalog_id"]] = m
        source_names += [META, META_REPORT]
    if updates:
        source_names.append("library_updates.csv")
        for r in updates:
            if not r["catalog_id"] or r["catalog_id"] in metadata:
                raise ValueError("Post-export catalog ID missing or duplicate")
            metadata[r["catalog_id"]] = {
                "catalog_id": r["catalog_id"], "catalog_title": r["title"],
                "catalog_artist": r["artist"], "catalog_album": r["album"],
                "catalog_release_date": r["catalog_release_date"],
                "catalog_genre": r["catalog_genre"], "duration_ms": r["duration_ms"],
            }
    all_ids = {r["catalog_id"] for r in items if r["catalog_id"]}
    if not metadata.keys() <= all_ids:
        raise ValueError("Metadata ID outside complete export")
    audit_members = grouped(items, lambda r: r["record_id"])
    ambiguous_ids = {rid for rid, rs in audit_members.items() if len({r["isrc"] for r in rs if r["isrc"]}) > 1}
    groups = grouped(items, lambda r: ("ISRC:" + r["isrc"]) if r["isrc"] else ("ITEM:" + r["export_item_id"]))
    features = [source_for_group(group, audit_by_id, ambiguous_ids, metadata) for group in groups.values()]
    if sum(r["source_item_count"] for r in features) != len(items):
        raise ValueError("Not every source item is represented")
    if len({r["recording_group_id"] for r in features}) != len(features):
        raise ValueError("Duplicate analysis group")
    write_csv(feature_output, features)

    top = bucket_comparison(items, lambda r: r["artist"])
    base_rate = ratio(sum(r["favorite_playlist"] == "1" for r in items), len(items))
    for r in top:
        r["favorite_lift_over_library"] = round(r["favorite_share"]/base_rate,3) if base_rate else None
    favorite_rank = sorted(top, key=lambda r: (-r["favorite_items"], -r["items"], r["label"]))
    stable = sorted([r for r in top if r["items"] >= 5], key=lambda r: (-r["favorite_share"], -r["items"], r["label"]))
    # Explicit featured-credit extraction from titles is separate from lead
    # artist stats; artist identity aliases are not assumed.
    feature_counts = defaultdict(Counter)
    for r in items:
        for credit in re.findall(r"[\[(]\s*(?:feat\.|featuring)\s+([^\])]+)[\])]", r["title"], flags=re.I):
            for guest in {s.strip() for s in re.split(r"\s*(?:,|&|\band\b)\s*", credit) if s.strip()}:
                feature_counts[guest]["items"] += 1
                feature_counts[guest]["favorites"] += r["favorite_playlist"] == "1"
    featured = sorted(({"credit": k, **v} for k,v in feature_counts.items()),
                      key=lambda r: (-r.get("favorites",0),-r["items"],r["credit"]))
    annotated = [r for r in features if r["descriptors"]]
    ordinary = [r for r in features if r["favorite_playlist"] == "0"]
    favorites = [r for r in features if r["favorite_playlist"] == "1"]
    # Metadata coverage for all analytical groups, without inventing missing labels.
    coverage = {}
    for field in ("catalog_release_date","catalog_genre","release_year_proxy","audit_genres",
                  "descriptors","tempo","energy","duration_ms"):
        coverage[field] = {"all_known": sum(bool(r[field]) for r in features),
                           "favorite_known": sum(bool(r[field]) for r in favorites),
                           "other_known": sum(bool(r[field]) for r in ordinary)}
    sensitivity_rows = [r for r in features if r["artist"].casefold() not in {"mase","donell jones","fabolous"}]
    central_era = [r for r in features if r["release_year_proxy"] and 1995 <= int(r["release_year_proxy"]) <= 2009]
    outside_central = [r for r in features if r["release_year_proxy"] and not 1995 <= int(r["release_year_proxy"]) <= 2009]
    report = {
        "schema_version": 1,
        "source_sha256": {name: hash_file(data / name) for name in source_names},
        "feature_table_sha256": hash_file(feature_output),
        "counts": {
            "source_song_items": len(items), "post_export_confirmed_additions": len(updates), "favorite_playlist_items": sum(r["favorite_playlist"] == "1" for r in items),
            "isrc_or_item_groups": len(features), "favorite_groups": len(favorites), "other_groups": len(ordinary),
            "distinct_display_artist_credits": len({r["artist"] for r in items}),
            "unique_album_names": len({r["album"] for r in items}),
            "listed_artist_names": len(read_csv(data / "library_export_artists.csv")),
            "catalog_exact_item_matches": len(metadata), "public_catalog_ids": len(all_ids),
            "historical_feedback_records": len(read_csv(data / "feedback.csv")),
            "prior_exposures": len(read_csv(data / "seen_recommendations.csv")),
            "historical_only_exclusion_ids": len(set(audit_by_id) - set(audit_members)),
            "multi_isrc_exclusion_groups_withheld_from_annotation_transfer": len(ambiguous_ids),
        },
        "coverage": coverage,
        "release_year_basis_counts": dict(Counter(r["release_year_basis"] for r in features)),
        "catalog_vs_audit_year_disagreements": sum(bool(r["prior_audit_year"] and r["catalog_release_date"] and r["prior_audit_year"] != r["catalog_release_date"][:4]) for r in features),
        "eras": bucket_comparison(features, lambda r: era(r["release_year_proxy"])),
        "catalog_genres": bucket_comparison(features, lambda r: r["catalog_genre"] or "unknown"),
        "catalog_genre_families": bucket_comparison(features, lambda r: genre_family(r["catalog_genre"])),
        "eligible_window_context": bucket_comparison(features, lambda r: eligibility_context(r["release_year_proxy"])),
        "historical_feedback_counts": dict(Counter(r["feedback"] for r in read_csv(data / "feedback.csv"))),
        "artist_credit_counts": top, "top_favorite_artist_credits": favorite_rank[:40],
        "favorite_share_artists_min_5_items": stable[:40],
        "explicit_feature_credit_counts": featured[:40],
        "descriptor_comparison": feature_comparison(features,"descriptors"),
        "audit_genre_comparison": feature_comparison(features,"audit_genres"),
        "tempo_comparison": feature_comparison(features,"tempo"),
        "energy_comparison": feature_comparison(features,"energy"),
        "combinations": combination_comparison(features),
        "sensitivity_without_mase_donell_fabolous_lead_credits": combination_comparison(sensitivity_rows),
        "central_era_genre_families": bucket_comparison(central_era, lambda r: genre_family(r["catalog_genre"])),
        "other_known_year_genre_families": bucket_comparison(outside_central, lambda r: genre_family(r["catalog_genre"])),
        "central_era_combinations": combination_comparison(central_era),
        "other_known_year_combinations": combination_comparison(outside_central),
        "historical_rating_cross_tab_current_groups": dict(Counter(
            (r["historical_preference"] or "unknown") + ("|playlist-favorite" if r["favorite_playlist"] == "1" else "|other") for r in features)),
        "limitations": [
            "All source snapshot items and confirmed post-export additions are represented. ISRC duplicates are grouped only for musical comparisons; absent codes remain distinct and artist statistics use exact source items.",
            "Favorite Songs playlist membership is a preference signal but other library items are not dislikes. Historical feedback/tier ratings are separate and not independent observations.",
            "Catalog genre and date are store metadata, not listening analysis or guaranteed original recording year. Audit year is provisional; catalog edition year is used only as a proxy when audit year is missing.",
            "Unknown sound descriptors remain unknown. The annotated subset may be selection-biased, and comparisons are descriptive rather than measured acoustic similarity or validated prediction accuracy.",
            "Artist display credits are not canonical person identities; featured credits are text-parsed and not universal. All eras inform taste; only candidate eligibility uses 1989–2016.",
        ],
    }
    profile_output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=D)
    parser.add_argument("--features", type=Path, default=D / "library_taste_features.csv")
    parser.add_argument("--output", type=Path, default=D / "taste_profile.json")
    a = parser.parse_args()
    report = build(a.data, a.features, a.output)
    print(json.dumps(report["counts"], ensure_ascii=False, indent=2))
    print(json.dumps(report["coverage"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
