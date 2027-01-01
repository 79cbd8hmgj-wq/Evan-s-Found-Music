# Evan's Found Music

A personal music discovery and rediscovery system grounded in the listener's entire musical history. The approved direction is documented in [Rediscovery-first direction](docs/REDISCOVERY_POLICY.md). The existing automated v4 serving policy remains unchanged pending implementation; the first rediscovery pilot is manually curated and recorded separately.

The repository contains multiple screenshot archives of the music library (`Music.zip`, `Archive.zip`, and future ZIP additions) plus a diversity-aware recommendation engine. All source archives are treated as one library corpus and deduplicated into a canonical exclusion set.

## Current data

The complete Apple Music song export dated 2026-12-29 is now the authoritative current inventory. See [library export](data/library_export.csv), [source and count definitions](docs/LIBRARY_EXPORT.md), and the reproducible [catalog summary](data/catalog_summary.json).

- **1,213 confirmed current song items**, including **186 playlist favorites** (the original 1,182-item export plus thirty-one confirmed additions; the other 1,027 are not presumed disliked).
- **1,204 current exclusion identities**, with 43 historical-only identities retained for a total of 1,247. The source table preserves every catalog item and its separate ID/ISRC, including multiple versions.
- **447 listed artist names** and 512 distinct song artist display credits; private artist/local-song IDs are omitted.
- **466 historical feedback records** (including 155 stars and 14 special favorites) and 644 tracked recommendation exposures across 37 batches. Playlist membership is separate from historical feedback.
- **628 eligible inventory records**, including 20 researched but unissued candidates after [fast-track round 1](data/batches/2026-12-29-fast-track-1.json), [round 2](data/batches/2026-12-29-fast-track-2.json), [round 3](data/batches/2026-12-29-fast-track-3.json), [round 4](data/batches/2026-12-29-fast-track-4.json), [round 5](data/batches/2026-12-31-fast-track-5.json), [round 6](data/batches/2026-12-31-fast-track-6.json), [round 7](data/batches/2026-12-31-fast-track-7.json), and [round 8](data/batches/2026-12-31-fast-track-8.json).

The [complete-library taste profile](docs/taste-profile-complete-2026-12-29.md) supersedes the [screenshot-era analysis](docs/taste-profile-2026-12-29.md) for new recommendations. Its [feature table](data/library_taste_features.csv) represents all 1,213 confirmed song items in 1,207 ISRC/item groups; the original export’s exact-ID catalog hydration resolved 1,153 of 1,176 public song IDs. The generated [taste profile JSON](data/taste_profile.json) compares playlist favorites with other current music using catalog metadata and available prior annotations; sonic characteristics remain unknown where unannotated.

Regenerate the summary and revalidate candidates after changes:

```bash
python scripts/catalog_report.py --output data/catalog_summary.json
python scripts/validate_data.py
python scripts/validate_reviewed_candidates.py
python scripts/build_taste_profile.py
```

## What v1 does

- excludes known library tracks, including common catalog-format variants;
- learns separately from starred, added, skipped and rejected songs;
- scores candidates against multiple individual taste anchors instead of one narrow centroid;
- reserves room for exploration;
- diversifies each batch so one sound, artist or lane does not take over;
- enforces the Found Music **1989–2016** discovery boundary by default;
- indexes any number of ZIP-based library sources.

## Quick start

```bash
python -m pip install -e '.[dev]'
pytest

# Index every ZIP archive in the repository root.
python scripts/index_music_zip.py

found-music \
  --candidates data/candidates.csv \
  --feedback data/feedback.csv \
  --library data/library.csv \
  --seen data/seen_recommendations.csv \
  --size 15
```

`data/candidates.csv` uses:

```text
title,artist,year,genres,tags
```

`data/library.csv` additionally includes `record_id,canonical_title,canonical_artist`; the last two fields hold identity aliases for exclusion. Join the library and its enriched analysis table (`data/library_audit.csv`) on `record_id`. Use the audit table for artist, era, and sound comparisons; it retains metadata sources and uncertainty.

Candidate tracks without a known year are excluded by default so the 1989–2016 boundary cannot be bypassed accidentally. Use `--allow-unknown-year` only for deliberate testing.

See `docs/ALGORITHM.md`, `docs/INGESTION_STATUS.md`, and `docs/CANDIDATE_PIPELINE.md` for design and data status.

## November 2026 P1 reconciliation

The current dataset includes 44 user-confirmed latest library additions (19 starred), plus two 20-song discovery rounds. Round 1 recorded 6 adds including 2 stars and 4 confirmed already-owned recommendations; its other 10 outcomes are not assumed to be explicit skips. Round 2 recorded 8 adds including 3 stars and 12 explicit skips. Where an item already existed, its evidence was retained and stronger explicit feedback promoted rather than duplicated by exact local song key.

The formerly ineligible entries in the candidate pool were moved to `data/candidate_quarantine.csv` with `already-known-or-served` reasons. These historical records remain inspectable and are not deleted. The candidate pool has been expanded to 1,000 records using catalog search with per-query caps. Catalog dates and version identities still require careful interpretation.

The `found-music` CLI now reads `data/seen_recommendations.csv` automatically; an explicit `--seen` path overrides it. The CLI errors if that ledger is unavailable rather than silently serving repeats. Tracks generated manually outside the CLI are **not** evidence of measured performance of this engine. New recommendation batches must record exposure when issued and collect outcomes afterward.

A number of November screenshot-derived entries lack verified release year and/or genre metadata. Their ownership and feedback status are explicit, but music similarity scores should not be interpreted as fully calibrated until metadata is enriched.

## Issue a reproducible discovery round

For future recommendations that will actually be presented to the listener, use:

```bash
python scripts/validate_data.py
python scripts/backtest_rounds.py
python scripts/compare_scoring.py
python scripts/serve_batch.py --batch-id 2026-11-round-3 --size 20
```

The serving command **records** the issued tracks in `data/seen_recommendations.csv` and produces a scored, timestamped manifest at `data/batches/<batch-id>.json`. Commit both files as one change before sharing the batch outside the current working tree. Do not rerun the same batch ID. The CLI's older `found-music` command can inspect rankings but does **not** record them; do not use it to issue live recommendations.

This project distinguishes an *offline ranking comparison* from a *prospective acceptance rate*. Older rounds are backtested in their file order with no presumed pre-existing seed, because the accumulated feedback CSV contains future information. The system cannot claim improving prospective performance until multiple recorded, outcome-complete engine-generated rounds have been evaluated.

Current `data/historical_rounds.csv` includes the fully classified November Round 2. The other recent round contains confirmed additions and ownership duplicates but no explicit ratings for the remaining non-additions, so it is not treated as a fully labelled comparison.

The initial 1,000-candidate inventory is in place. Continue replenishing and improving recording-identity and release-year verification before treating this as a fully comprehensive discovery catalog.

## Catalog candidate replenishment

The candidate-replenishment pipeline reads the queries in `data/catalog_queries.txt`, searches Apple's public iTunes catalog (US storefront), filters for catalog years 1989–2016, excludes known library/feedback/served songs, and caps accepted candidates per query to protect breadth.

```bash
# Preview the next 300 candidates without changing the inventory
python scripts/replenish_candidates.py --target 1300

# Generate and validate an actual proposal
python scripts/replenish_candidates.py --target 1300 --apply
python scripts/validate_data.py
pytest -q
```

The initial diversified build preserved the 73 baseline eligible records, imported 927 new entries from 31 search queries, and now contains 1,000 records representing 338 distinct credited artist names. See `data/catalog_replenishment_report.json` and `docs/CANDIDATE_PIPELINE.md` for provenance and caveats. Catalog release year is not necessarily the recording's original release year.

`.github/workflows/catalog-candidates.yml` creates live catalog proposals in CI and weekly once deployed on the default branch. These are artifacts for review, not auto-merged library mutations.

## V3 artist diversity policy

Prospective `serve_batch.py` runs now use a separate v3 selection policy. The historical v2 ranking API remains unchanged for comparisons. For a 20-song batch, target 6 established-credit tracks, 8 tracks whose credited names are absent from the library, feedback and exposure ledger, and 6 exploration tracks. Exploration prioritizes distance from positive anchors and unfamiliar credits, not the same relevance objective as exploitation. The previous three batch IDs are an initial exclusion window, with explicit fallback counts when the pool cannot fill a round. A strict within-round shared-credit cap includes text-parsed title features and multi-artist credits; it is never relaxed. The manifest reports quota results, shortfalls and recent-credit reuse. Text aliases are not canonical artist IDs, and a collaborator may be uncredited in catalog metadata.

Catalog replenishment prioritizes lower-inventory query names and limits new inventory to eight tracks per normalized primary artist across queries (existing over-cap rows are preserved). New seed artists broaden sourcing; they are not recommendations, and no actual catalog refresh is claimed here. Future work: metadata-rich sound-based retrieval and prospective outcome evaluation.

## V4 relevance-first policy (supersedes V3 for future serving)

No fixed quotas for familiar artists, unfamiliar artists or exploration. Rank all eligible songs together by taste relevance and existing song-level novelty, with a soft logarithmic penalty for lifetime artist recommendation frequency and a separate recent exposure penalty over the last three issued batch IDs. Familiar library artists are not penalized for being owned or liked. Recent artists remain eligible and can win when their musical fit is strong. Retain within-batch credited-artist cap, recording exclusions and 1989–2016 gate. Record familiarity and reuse as descriptive metrics only. Initial penalty constants are 0.12 and 0.14; these require calibration through listening outcomes. Candidate-pool catalog relevance and artist identity remain separate quality concerns; historical v3 selection remains available for comparison.

## December 2026 rediscovery reset

The five discovery lanes and recognition-first feedback design are documented in `docs/REDISCOVERY_POLICY.md`. See `data/batches/2026-12-11-rediscovery-1.json` for the first manual pilot. It is not an automated scoring result. Earlier catalog draft matches are superseded by the final manifest.
