# Candidate evidence pass — 2026-12-29

## Purpose

Select songs using track-level evidence and the entire taste profile, not broad genre or favorite-artist gates. This is a research snapshot, **not an issued batch or a prediction of listening outcomes**. The candidate eligibility window remains 1989–2016.

## Complete-export follow-up

This document describes the initial 756 → 707 candidate pass. The subsequent complete [library export](LIBRARY_EXPORT.md) superseded earlier catalog ownership flags: 34 additional inventory candidates, including one of the 44 researched entries, were removed from eligibility. At that point the queue had 43 unissued tracks and the broader inventory had 673. The subsequent [first fast-track round](../data/batches/2026-12-29-fast-track-1.json) issued 20 of those tracks, leaving 23 researched and 653 inventory records. See the [export reconciliation report](../data/library_export_reconciliation.json) for the preserved records.

## Inventory reconciliation

| Item | Count |
| --- | ---: |
| Starting candidate records | 756 |
| Quarantined or held | 72 |
| Newly researched eligible candidate records | 23 |
| Remaining inventory | 707 |
| Researched unissued records (21 existing + 23 newly sourced) | 44 |
| Tracks with additional track-specific text sources | 10 |
| Tracks with source-supported musical descriptions | 9 |

A separate [screening report](../data/candidate_screening_report.json) preserves all removed rows and original catalog-query provenance where available. Breakdown:

| Reason | Records |
| --- | ---: |
| known-recording-alternate-edition | 9 |
| previous-catalog-ownership-exclusion | 3 |
| query-title-collision-unreviewed | 48 |
| nonstandard-track-version-review | 7 |
| known-title-version-review | 2 |
| competing-unissued-version-review | 2 |
| confirmed-owned-catalog-and-user | 1 |

Search-title collisions are holds because the credited artist does not match the query, not because the artist or genre is unwanted. Nonstandard versions and competing unissued editions are also review holds; a genuinely distinct remix can merit separate consideration. The previous catalog-ownership exclusions are preserved but have not been rechecked. A radio edition of a previously owned and served recording returned `inLibrary=false` on lookup and was excluded before insertion.

Two confirmed owned recordings were added to the library, including one explicitly favorited by the user. Ordinary Apple library presence provides no positive rating on its own. The exact prior 484 exposure records remain unchanged.

## Evidence queue

[Reviewed candidate research](../data/reviewed_candidates.json) is an unranked queue for later comparison and manual selection. It contains a catalog identity, ISRC, title and artist, album and catalog date, duration, available composer information, exact-song library flag at lookup, inventory identity, a proposed taste lane, and references to existing library record IDs. It distinguishes:

- Catalog identity and fit hypothesis: confirmed metadata and a plausible comparison, but no verified sonic description.
- Catalog plus credit source: additional documented track credits.
- Catalog plus text sound source: specific musical characteristics paraphrased from a linked review, interview or other text source. These are not measured acoustic properties.

The lanes below are hypotheses for comparison, not quotas. The same song can appeal for multiple reasons. "Recognition unknown" is not a claim that the listener has never heard the song.

| Proposed taste lane | Researched records |
| --- | ---: |
| polished-rap-rnb-crossover | 14 |
| smooth-rnb | 8 |
| harder-lyrical-rap | 3 |
| soulful-sample-funk-rap | 5 |
| atmospheric-reflective-crossover | 2 |
| alternative-pop-crossover | 6 |
| rhythmic-pop-dancehall | 6 |

Catalog dates may reflect editions; independent original release-year verification is still incomplete. Exact-US-catalog `inLibrary=false` is not sufficient to exclude other versions or playlist copies. The metadata is not audio analysis, and no audio was fetched or listened to for this pass. Artist familiarity is a connection, not a recommendation filter; the music's fit still needs listening feedback.

## Usage

Run from the repository root:

```bash
python scripts/validate_data.py
python scripts/validate_reviewed_candidates.py
python scripts/catalog_report.py --output data/catalog_summary.json
```

Before serving a batch, re-check the reviewed candidates against current library, feedback, seen and quarantine evidence, resolve conflicting or uncertain editions, and use the full taste profile for selecting across multiple sounds. The queue is a snapshot and must be refreshed or updated when records are served or become owned. Never add a research-only track to the exposure ledger. Add only actual issued tracks there and record listener responses separately. The production scoring and serving policy remains unchanged by this pass; the evidence queue is deliberately separate rather than treated as an automatically validated ranking.
