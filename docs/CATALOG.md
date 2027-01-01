# Found Music catalog

## Current data contract

The dated complete Apple Music export is the current inventory source of truth. The compatibility library and audit tables retain current and historical exclusion identities; see [the export guide](LIBRARY_EXPORT.md). No live account sync is implied. Use the generated [catalog summary](../data/catalog_summary.json) when answering questions about the latest tracked collection.

| File | Purpose |
| --- | --- |
| `data/library_export.csv` | Complete current snapshot: one row per song item with public catalog ID if available, ISRC, album, display credits, favorite-playlist flag and stable exclusion record ID. |
| `data/library_updates.csv` | Confirmed post-export additions and favorite flags, linked to batch outcomes and catalog metadata; leaves original export unchanged. |
| `data/library_export_artists.csv` | Listed artist names, without account-scoped IDs. |
| `data/library_export_reconciliation.json` | Import provenance, historical-only IDs, candidate removals and initial matching methods. |
| `data/library_catalog_metadata.csv` | Public exact-ID catalog metadata snapshot, with separate checksum/provenance report; no audio. |
| `data/library_taste_features.csv` | Deterministic ISRC/item-group feature table representing every current export item; current playlist flags and prior annotations remain separate. |
| `data/taste_profile.json` | Full-library preference comparisons, artist breadth, date/genre coverage and descriptive associations. |
| `data/library.csv` | Current plus historical exclusion identity compatibility projection. Stable `record_id`, original recorded title/artist, year/genres/tags and optional additional identity alias. |
| `data/library_audit.csv` | Metadata and taste comparison table, joined by `record_id`. Includes canonical display credits, version, year, genres, provisional musical characteristics, tempo/energy, preference and metadata source/status. |
| `data/feedback.csv` | Effective explicit feedback, separate from ownership. A star/favorite or addition is positive evidence; a skip is a non-addition or skipped recommendation, not a proven dislike. |
| `data/feedback_duplicate_archive.csv` | Exact repeated rows removed from effective feedback; original source line and all fields retained. Identical records lacked independent event IDs. |
| `data/seen_recommendations.csv` | Recommendation exposure, even when the listener has not rated a song. Never re-issue previously surfaced tracks. |
| `data/batches/*.json` | Issued rounds and their documented outcomes, with available source/catalog evidence. |
| `data/candidates.csv` | Eligible unserved candidate inventory, not owned music. |
| `data/candidate_quarantine.csv` | Excluded candidates and reason for exclusion; review holds are not negative preference. |
| `data/reviewed_candidates.json` | Unissued track-level research snapshot, with catalog identities, source-backed descriptions where available, and owned-anchor references. |
| `data/candidate_screening_report.json` | Full removed rows, provenance, lookup exclusions and ownership reconciliation for the evidence pass. |
| `data/catalog_summary.json` | Deterministic, generated statistics and validation report. |
| `Music.zip`, `Archive.zip` | Original screenshot evidence, retained. |

## Reconciliation (2026-12-29)

The 547 original library rows and 547 audit rows were aligned. Every audit ID was contiguous, and 535 row identities matched the existing normalization; the other 12 were reviewed as documented recording title/billing variants. Their two identities are now linked by an explicit alias for exclusion. No existing owned track was removed.

Four confirmed outcomes in [the December 11 rediscovery batch](../data/batches/2026-12-11-rediscovery-1.json) had feedback but were absent from the owned inventory: Aaliyah's *Try Again*, Mase's *Do You Remember*, Donell Jones's *Better Start Talking* (star), and Stephen Marley's *Hey Baby*. Each was appended to both library and audit using its batch evidence. Sound descriptors remain blank pending actual evidence. Seven exactly identical feedback records were archived and excluded from effective scoring. Two already-known candidate records were moved to quarantine.

390 missing years and 428 missing genre fields were populated from their linked audit rows; existing nonblank values were preserved. These copied values inherit the audit's metadata quality and are not independently verified. Three pre-existing release-year discrepancies remain explicitly listed in the summary.

### Follow-up evidence pass

The subsequent [candidate evidence pass](CANDIDATE_EVIDENCE.md) added two owned records: the user's explicitly favorited *I'm No Killa* (record 552, interpreted as a star) and exact catalog-owned *You Came Up* (record 553, ordinary ownership only). All sonic fields remain unknown. The current counts are in the generated summary; the taste profile remains a dated analysis of the preceding 551-record snapshot.

## Complete export

The subsequent full import maps 1,182 song items to 1,173 current exclusion identities, retains 43 historical-only identities without claiming they remain owned, and preserves all 346 effective feedback records. All original catalog rows are represented without account-scoped IDs. The 176 playlist favorites are a distinct current preference signal, not new recommendation feedback; use the export summary for current counts. The full export disqualified 34 more candidates, including one researched candidate with an alternate catalog ID for the same ISRC.

## Adding new evidence

1. Match the recording against both the library's recorded identity and the audit's canonical identity. Preserve version/remix distinctions when known. If ambiguous, flag for review.
2. Append a new integer `record_id` to both library tables for newly confirmed ownership. Never reuse IDs, even if a record is corrected. Keep the original recorded credit in the library and the best supported display credit in the audit. When their normalized identities differ, populate both canonical alias fields in the library.
3. Preserve explicit feedback separately. Use `star`, `favorite`, `added` or `owned` for the audit's current preference. Ordinary ownership is not evidence of dislike. Do not infer an addition, star, recognition, or dislike from mere exposure.
4. Record metadata sources and uncertainty. Leave unknown characteristics blank; do not guess listening frequency, recording dates, or sonic attributes. Treat genre and descriptor labels as overlapping and provisional where indicated.
5. Record every issued recommendation in its batch and exposure ledger. Keep known or served recordings out of the candidate inventory, including aliases.
6. Run `python scripts/catalog_report.py --output data/catalog_summary.json` and `python scripts/validate_data.py` from the repository root, and commit the changed source tables and generated summary together. The report rejects ID, ownership, feedback, and candidate-exclusion inconsistencies.

## Comparing the collection

Use the audit's preferred (favorite + star), added, and ordinary owned groups separately. The generated report gives eligible nonblank denominators, overlapping feature counts, proportions and preferred/owned lift. Artist counts are exact display credit strings, not canonical person-level artist totals. Unknown metadata stays outside the denominator for each feature group. A high association may be unstable for rare labels, and the provisional sound annotations are not measured audio features.

The discovery eligibility window (1989–2016) applies to candidates, not to owned tracks or taste analysis. Use all library eras and the separately documented rediscovery lanes for discovery decisions. No production ranking algorithm or eligibility policy changes are implied by descriptive comparisons.

## Remaining work

Resolve the three conflicting years and remaining unknown years/genres; verify release and version provenance, and enrich incomplete musical characteristics without inventing details. New listening outcomes after the most recent tracked batch require user-supplied evidence. Continue using the current serving policy until a separate, evidence-backed comparison warrants a change.
