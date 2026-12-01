# Foundational taste and candidate audit — 2026-12-01

## Source and scope
Snapshot: commit 2a4df6fddf119cbd353456fadc678007262098e6 (Round 9 merge). Counts are CSV records, not a fresh Apple Music account export or verified unique recordings. Round 8 and 9 outcomes remain unknown. Source files: data/library.csv, data/feedback.csv, data/candidates.csv, data/seen_recommendations.csv, data/historical_rounds.csv, data/catalog_queries.txt, src/found_music/scoring.py, src/found_music/serving.py, src/found_music/candidate_discovery.py. Project Music Taste Analysis.txt and Found Music Playlist.txt document earlier targeted listening outcomes.

| Dataset | Rows | Missing genres | Missing year | Single genre label |
|---|---:|---:|---:|---:|
| Library | 493 | 430 | 386 | 30 |
| Feedback | 300 | 86 | 37 | 102 |
| Candidates | 804 | 0 | 0 | 803 |
| Seen | 364 | 118 | 118 | 144 |
| Historical outcomes | 152 | 69 | 20 | 35 |

Feedback: 131 star, 14 favorite, 57 added, 98 skipped. Historical outcomes: 34 added, 15 star, 2 favorite, 101 skipped; not necessarily a representative evaluation cohort. Candidates: 360 R&B/Soul, 228 Hip-Hop/Rap, 97 Pop, 24 Soundtrack, 22 Reggae, 11 Rock, 6 Alternative. These are literal catalog genre labels, not mutually exclusive normalized audio categories. 803 candidates carry itunes-catalog as their tags field, one apple-music-catalog. No demonstrated candidate acoustic feature coverage. 359 library rows have empty tags; many other tags are provenance or feedback labels. Library ownership is not currently a preference input to score_candidate. V4 uses it for exclusion and descriptive familiarity only. _meaningful_tags excludes only two source tags, allowing source IDs, round labels and rating markers into feature matching. Existing missing metadata is not evidence of disinterest in a genre.

## Qualitative taste hypotheses (not quotas or acoustic measurements)
- Melodic rap/R&B crossover: Everything, Everyday, Everywhere; Bust It Baby Pt. 2; So What; Gangsta Lovin'.
- Soulful/sample-led rap: Sugar Hill; Luchini; The Light; Music; Get By.
- Energetic rap: m.A.A.d city; Grindin'; Knuck If You Buck; Still Tippin'; Party Up.
- Rhythmic electronic pop: Give It to Me; Say It Right; The Way I Are; Promiscuous; Poker Face.
- Atmospheric R&B: Exchange; Often; Right My Wrongs; Bad; Lotus Flower Bomb.
- Dancehall/crossover: Like Glue; Hold Yuh; Move Ya Body; Turn Me On; No Letting Go.
- Alternative/pop-rock: Pompeii; Still Into You; Feel Good Inc.; All the Right Moves; Numb / Encore.
- Dance/electronic: Stereo Love; I Need Your Love; Move Your Feet; How Deep Is Your Love.
Some owned reference tracks fall outside the discovery-year boundary; they can inform taste without being eligible recommendations.

## Remediation sequence
1. Normalize identities and enrich library/feedback recording metadata, retaining original rows and source provenance; distinguish original recording year from catalog edition year. Resolve ambiguous matches manually or leave unknown. No invented tags.
2. Separate provenance, outcome labels and musical descriptors. Add tests ensuring administrative tags never contribute to similarity. Keep ownership as a weak positive signal only when not superseded by explicit feedback; avoid double counting and distinguish current vs historical evidence.
3. Audit sourcing by requested artist vs actual credit, reject title-only search collisions from that retrieval route, retain legitimately relevant tracks if independently sourced. Screen intros, alternate versions, catalog years and already-owned tracks. Do not discard a track merely for an unfamiliar artist.
4. Source candidates using track-level musical similarity and multiple reference songs across library patterns, with auditable retrieval provenance; evaluate free metadata sources and lawful available preview-based features before choosing. No fixed artist, genre or exploration quotas. Do not claim preview embeddings describe full recordings.
5. Evaluate source coverage and rank quality before deploying further ranking changes. Compare V4 against an enriched-data baseline on temporally valid feedback; distinguish manually curated rounds from algorithm-only runs. Track acceptance, stars, repeated artist exposure, duplicate rates, feature coverage, and sound redundancy without treating diversity as a fixed quota.
6. Preserve production V4, all existing feedback, and issued rounds until quality and regression checks pass. Round 8 and 9 remain unrated; no new batch issued by this audit.

## Limitations
Counts are from repository data, not a complete independent re-transcription of screenshot archive. Audio not listened to or analyzed here. Qualitative patterns are hypotheses grounded in listed owned tracks and prior taste notes. No external metadata source has yet been validated; no enrichment or candidate rebuild executed.
