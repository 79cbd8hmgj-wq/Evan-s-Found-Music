# Complete library snapshot — 2026-12-29

## Source and counts

The user supplied a complete CSV export of Apple Music. Its 1,805 rows are not 1,805 songs:

| Source section | Rows | Interpretation |
| --- | ---: | --- |
| Library Songs | 1,182 | Current song items |
| Favorite Songs | 176 | Playlist memberships; all are already in Library Songs |
| Library Artists | 447 | Listed artist names, not songs |

The Library Songs rows carry the exporter type label `Favorite`; that label is not a distinct favorite rating. The separate Favorite Songs playlist provides the actual 176 playlist memberships. Nonmembership does not imply dislike, and previous explicit recommendation feedback and the special favorites tier remain unchanged.

[Current export](../data/library_export.csv) preserves every song item, display title, artist, album, ISRC if supplied, public numeric catalog ID if supplied, favorite-playlist membership, and linked exclusion identity. The 447 account-scoped artist IDs and six account-scoped local-song IDs are deliberately omitted; [artist names](../data/library_export_artists.csv) and the six local song records are retained. The raw private export is not committed. The source SHA-256 is recorded in the [reconciliation report](../data/library_export_reconciliation.json).

## Counting correctly

| Metric | Count |
| --- | ---: |
| Current song items | 1,182 |
| Playlist favorite items | 176 |
| Other current song items | 1,006 |
| Items with ISRC | 1,153 |
| Unique nonblank ISRCs | 1,147 |
| ISRC-grouped items (treat unknown ISRCs separately) | 1,176 |
| Current recommendation exclusion identities | 1,173 |
| Historical-only exclusion identities | 43 |
| Current + historical exclusion identities | 1,216 |

The source contains six repeated nonblank ISRC groups. All entries are retained. Three additional exclusion groups contain distinct ISRCs with overlapping title/artist aliases; grouping them for recommendation safety does not assert that all versions are the same recording. A missing ISRC is not evidence of uniqueness. The full source catalog item count, ISRC-based count and exclusion-family count answer different questions.

## Linking historical records

Of 553 pre-import exclusion identities, 510 link to the current export. The remaining 43 stay available for historical feedback and deduplication, not current ownership counts; some may be alternate versions requiring review. New exclusion identities receive 663 new stable record IDs. Matching uses catalog IDs where available, existing engine aliases, edition-normalized title/credit matches, and four manually reviewed spelling/display aliases. Fuzzy similarities and clearly distinct remixes are not automatically treated as equivalent legacy recordings.

The import preserves the 346 historical feedback rows and 484 exposure rows byte-for-byte. Playlist favorites are stored separately rather than generating recommendation ratings. The compatibility loader reads export aliases into the linked exclusion identities so future recommendation checks see alternate catalog credits, while the complete source table keeps separate catalog items.

The original export has no release-year, genre, tempo, energy or track-descriptor fields. Added audit identities leave these blank. The generated report compares current playlist favorites with current nonfavorites at the exclusion-family level, using available linked historical labels and omitting multi-ISRC families from annotation transfer. Presently 460 of 1,173 current exclusion identities have a musical-characteristics annotation. Comparisons are provisional, not listening or audio measurements; the subsequent [complete-library profile](taste-profile-complete-2026-12-29.md) uses this source together with separately retrieved exact-ID catalog metadata; the original export remains unchanged.

## Impact on discovery

The complete snapshot excluded another 34 candidates (707 → 673) and reduced the reviewed, unissued queue from 44 to 43. One reviewed catalog edition was linked by matching ISRC to a song in the full export even though the earlier exact catalog-ID library flag was false. The removed records and research are retained in the reconciliation report. No recommendations or feedback were created.

For later recommendations, use the current favorite playlist alongside independently recorded positive feedback, but preserve the rest of the full library as taste/context and exclusion evidence. Do not impose a genre gate. The 1989–2016 eligibility window applies to discovery candidates, not to the library. The scoring policy is not automatically retrained by this import.

## Reproduction and checks

The migration script is a one-time import of the first complete export onto the pre-import catalog. It refuses to append a second snapshot over the first; future refreshes need explicit identity/playlist reconciliation. Run against the pre-import source tables with the original CSV (not committed):

```bash
python scripts/import_library_export.py /path/to/export.csv --date 2026-12-29
python scripts/catalog_report.py --output data/catalog_summary.json
python scripts/validate_data.py
python scripts/validate_reviewed_candidates.py
```

The generated catalog summary hashes the normalized export and reconciliation files as well as the historical source tables.
