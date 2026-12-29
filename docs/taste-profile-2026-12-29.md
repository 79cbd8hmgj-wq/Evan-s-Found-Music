# Found Music — reconciled taste profile (2026-12-29)

## Scope

This profile uses the merged catalog at commit `c79789e8951f49bd6ff4e6c1ba7f1d0eef3d53ae`: 551 owned recordings, 158 preferred (14 favorite + 144 star), 76 added, and 317 ordinary owned. It extends the earlier December taste audit with the reconciled December 11 outcomes and current catalog. Sources: [catalog summary](../data/catalog_summary.json), [library audit](../data/library_audit.csv), [feedback](../data/feedback.csv), [candidate inventory](../data/candidates.csv), and [rediscovery pilot](../data/batches/2026-12-11-rediscovery-1.json).

The preference groups are mutually exclusive current library states. Ordinary ownership is a comparison group, not dislike. Positive feedback overlaps the library and is not an independent observation. Percentages for descriptors, genres, tempo and energy use nonblank records in each group. A song can have multiple overlapping descriptors. The annotations are provisional human/catalog descriptions, not measured audio features, listening frequency or causal predictors. Results are descriptive and may partly reflect annotation bias or selective exposure. Release years are the audit's recorded values, with unresolved edition/date conflicts.

## Executive taste profile

The defining preference is **melodic, rhythmic music with strong vocal identity**, most clearly expressed as hip-hop/R&B crossover. A rapper plus a memorable sung refrain, a smooth or bouncy groove, and a strong individual performance can produce exceptional fit. This is consistent with the listener's description of Mase's music and can arise in rap, R&B, dancehall, pop, and alternative crossover.

The 1995–2009 period is the strongest historical concentration. The rest of the library still matters: later atmospheric R&B, rhythmic electronic pop, dancehall, soulful/sample-based hip-hop, harder lyrical rap, and alternative/pop-rock remain supported lanes. Do not collapse them into one genre or restrict recommendations to the most frequent artists.

## Quantitative foundation

### Preference and musical characteristics

Known descriptor denominators: 12/14 favorites, 133/144 stars, 145/158 preferred combined, 71/76 added, 287/317 ordinary owned.

| Descriptor | Preferred count/rate | Added count/rate | Ordinary owned count/rate | Preferred/owned lift |
| --- | ---: | ---: | ---: | ---: |
| melodic-hook | 81/145 (55.9%) | 37/71 (52.1%) | 121/287 (42.2%) | 1.33 |
| rap-and-sung-hook | 60/145 (41.4%) | 28/71 (39.4%) | 62/287 (21.6%) | 1.92 |
| bouncy | 44/145 (30.3%) | 13/71 (18.3%) | 57/287 (19.9%) | 1.53 |
| smooth | 35/145 (24.1%) | 17/71 (23.9%) | 41/287 (14.3%) | 1.69 |
| sample-driven | 28/145 (19.3%) | 10/71 (14.1%) | 42/287 (14.6%) | 1.32 |
| syncopated | 22/145 (15.2%) | 6/71 (8.5%) | 32/287 (11.1%) | 1.36 |
| multi-rapper | 13/145 (9.0%) | 4/71 (5.6%) | 61/287 (21.3%) | 0.42 |
| aggressive | 2/145 (1.4%) | 1/71 (1.4%) | 22/287 (7.7%) | 0.18 |

The relative lift for rare tags such as soulful is unstable (9 preferred versus only 1 ordinary owned), and cannot establish a reliable general rule. Likewise, the lower relative representation of aggressive or multi-rapper labels must not become a ban: the collection contains clearly liked harder tracks.

### Combinations

For the following comparisons, "melody" means either melodic-hook or rap-and-sung-hook, and "groove" means at least one of smooth, bouncy, or syncopated. These shorthand definitions refer only to tracked tags, not an objective sound classification.

| Feature combination | Favorites | Preferred | Added | Ordinary owned |
| --- | ---: | ---: | ---: | ---: |
| Melody | 12/12 (100%) | 104/145 (71.7%) | 49/71 (69.0%) | 149/287 (51.9%) |
| Groove | 10/12 (83.3%) | 90/145 (62.1%) | 35/71 (49.3%) | 119/287 (41.5%) |
| Melody and groove | 10/12 (83.3%) | 74/145 (51.0%) | 25/71 (35.2%) | 77/287 (26.8%) |
| Sung rap hook and groove | 6/12 (50.0%) | 43/145 (29.7%) | 11/71 (15.5%) | 32/287 (11.1%) |
| Both melodic and sung rap hook | 4/12 (33.3%) | 37/145 (25.5%) | 16/71 (22.5%) | 34/287 (11.8%) |

Two favorites have missing descriptors. The 12 observed favorites with melody are useful anchors but not evidence that all favorites share a measured acoustic property.

### Sensitivity to familiar artists and era

Removing all exact primary-credit Mase, Fabolous, and Donell Jones records leaves 129 preferred and 278 ordinary owned records with descriptor annotations:

| Feature | Preferred without those artists | Ordinary owned without those artists |
| --- | ---: | ---: |
| Melodic hook | 71/129 (55.0%) | 119/278 (42.8%) |
| Rap-and-sung hook | 54/129 (41.9%) | 61/278 (21.9%) |
| Smooth | 30/129 (23.3%) | 41/278 (14.7%) |
| Bouncy | 37/129 (28.7%) | 55/278 (19.8%) |

This is a descriptive sensitivity check; featured appearances and alias credits can still be present. It supports the feature pattern beyond those three primary-credit strings.

Within 1995–2009 alone, rap-and-sung hooks occur in 51/114 preferred (44.7%) versus 42/166 ordinary owned (25.3%), and melodic hooks in 69/114 (60.5%) versus 68/166 (41.0%). Among other known-year records with descriptor annotations, rap-and-sung hooks occur in 9/31 preferred (29.0%) versus 20/121 ordinary owned (16.5%); melodic hooks are 12/31 (38.7%) versus 53/121 (43.8%). The sung-hook signal persists across these two coarse era groups; the standalone melodic-hook signal depends more on the central era. Smaller groups are uncertain.

### Genre is a supporting signal

Known genre denominators: 158 preferred, 76 added, 309 ordinary owned.

| Audit genre label | Preferred | Added | Ordinary owned |
| --- | ---: | ---: | ---: |
| Hip-hop | 57.6% | 61.8% | 67.0% |
| R&B | 29.7% | 38.2% | 19.7% |
| R&B crossover | 22.8% | 30.3% | 14.2% |
| Hip-hop crossover | 14.6% | 6.6% | 7.1% |
| Contemporary R&B | 12.7% | 14.5% | 7.8% |
| East coast rap | 12.0% | 13.2% | 12.6% |
| Southern rap | 7.0% | 5.3% | 7.1% |

Crossover-specific labels distinguish the preferred group better than hip-hop membership alone. Pop, dancehall, alternative, and other genres should remain in discovery when the musical evidence is compelling.

### Era

| Era | Preferred | Added | Ordinary owned |
| --- | ---: | ---: | ---: |
| Before 1995 | 3 | 3 | 8 |
| 1995–1999 | 38 | 23 | 37 |
| 2000–2004 | 39 | 31 | 59 |
| 2005–2009 | 43 | 11 | 75 |
| 2010–2014 | 20 | 6 | 50 |
| 2015–2019 | 8 | 2 | 69 |
| 2020 and later | 7 | 0 | 17 |
| Unknown | 0 | 0 | 2 |

1995–2009 accounts for 120/158 preferred (75.9%), 65/76 added (85.5%), 171/315 known-year ordinary owned (54.3%), and all 14 top favorites (nine from 1995–1999). Treat this as a soft preference, not a new discovery cutoff. The approved candidate boundary remains 1989–2016; tracks outside it can inform taste.

### Tempo and energy

Midtempo is common across the entire collection: 107/141 preferred (75.9%), 43/54 added (79.6%), and 201/250 ordinary owned (80.4%). It is a useful description, not a distinctive preference signal. High energy accounts for 63/133 preferred (47.4%) versus 129/250 ordinary owned (51.6%). Moderate energy accounts for 34/54 additions (63.0%), whereas low energy and slow tracks are less common but disproportionately represented in additions; slow tempo is 10/54 added (18.5%) compared with 13/250 ordinary owned (5.2%). The categories are subjective and incomplete. Include both club and slower R&B records.

## High-confidence reference artists and individual songs

Counts use exact display artist credits, which do not combine every featured appearance, alias or collaboration.

| Artist | Owned | Fav + star | Added | Comment |
| --- | ---: | ---: | ---: | --- |
| Mase | 22 | 10 | 4 | Four top favorites, multiple distinctive styles; three logged skips prevent artist-only inference. |
| Donell Jones | 10 | 6 | 2 | Two top favorites; melodic, smooth R&B anchor. |
| Fabolous | 8 | 6 | 1 | Two top favorites; rap/vocal crossover anchor; three logged skips. |
| 50 Cent | 13 | 1 | 1 | Frequent ownership does not equal strongest preference. |
| Kendrick Lamar | 8 | 0 | 0 | Ordinary ownership; not a negative rating. |
| Ludacris | 7 | 3 | 1 | Dynamic rap and club reference. |
| J. Cole | 4 | 3 | 0 | Crossover, sample-led, reflective rap. |
| AZ | 4 | 2 | 2 | Soulful/sample-based rap reference. |
| Ginuwine | 4 | 2 | 2 | Rhythmic and smooth R&B. |
| Big Punisher | 2 | 2 | 0 | Small sample; harder rap and R&B crossover both represented. |

Mase is a particularly rich source of reference records, with four favorite solo/lead-credit tracks and two other favorites featuring him ("Been Around the World" and "Top of the World"). However, neither Mase songs nor the music of any single artist should receive automatic recommendation status.

### The 14 favorite anchors

- Mase: Same N****s; All I Ever Wanted; What You Want; Feel So Good.
- Donell Jones: U Know What's Up; Shorty (Got Her Eyes On Me).
- Fabolous: Throw It In the Bag; Everything, Everyday, Everywhere.
- Nas: You Owe Me.
- Eve: Gangsta Lovin'.
- Puff Daddy & The Family: Been Around the World.
- Lil Jon & The East Side Boyz: Lovers and Friends.
- Ashanti: Rock Wit U (Awww Baby).
- Brandy: Top of the World.

These are references already owned, not candidates to recommend again.

## Taste lanes for sourcing and curation

The lanes overlap and are descriptive rather than fixed quotas or genre restrictions. They do not replace the five independent discovery/rediscovery categories in [REDISCOVERY_POLICY.md](REDISCOVERY_POLICY.md).

| Taste lane | Characteristics to seek | Positive owned reference songs |
| --- | --- | --- |
| Polished rap/R&B crossover | Rap verses plus sung hook; smooth swagger or danceable bounce; clear vocalist/rapper chemistry | What You Want; Gangsta Lovin'; You Owe Me; So What; Throw It In the Bag |
| Smooth and sensual R&B | Melodic vocals, easy groove, rhythmic phrasing or memorable hook; slower and midtempo options | U Know What's Up; Rock Wit U; Promise (Ciara); Southside; Lovers and Friends |
| Soulful, sample-led and funky rap | Soul/funk-influenced texture, distinctive samples, melodic or rhythmic hook | Sugar Hill; Luchini; Feel So Good; Why Don't We Fall In Love; Changes |
| Rhythmic pop and dancehall | Syncopation, vocal interplay, memorable hooks and danceable production | No Letting Go; Move Ya Body; Promiscuous; The Way I Are; Give It to Me |
| Later atmospheric and reflective crossover | Smooth or atmospheric sound, memorable chorus, strong melodic rap/R&B | Aston Martin Music; Nobody's Perfect; Lotus Flower Bomb; Bad; Another Round |
| Harder or lyrical rap with character | Compelling performance, atmosphere or an individual rhythmic identity; can be darker or more aggressive | Twinz; From Scratch; Ambitionz Az A Ridah; Rich N****z; Hands On the Wheel |
| Alternative and pop crossover | Strong lead vocal, memorable melody, rhythmic or layered production | Feel Good Inc.; Pompeii; All the Right Moves; Roses; Mind Your Manners |

## Recommendation implications

1. Search across familiar, forgotten, and unfamiliar artists, songs, and collaborations independently. Preserve the approved rediscovery categories, the 1989–2016 date gate, and all ownership, feedback and exposure exclusions.
2. Assess individual songs. Prioritize meaningful musical evidence, especially the combination of vocal hooks and groove, rather than generic artist similarity. Use the era preference softly and allow other taste lanes to compete.
3. Preserve enough variety that a single recent success does not consume the next round. The strongest anchors are guidance, not a strict filter. No hard genre quotas or new ranking rules are proposed.
4. Record exposure and subsequent feedback. Separate recognition, enjoyment, and library action. A skip or non-addition is not a reliable dislike label.
5. Do not assert predicted acceptance rates from these descriptive associations. In the December 11 manual pilot, 4/20 were accepted (three additions and one star); the lane counts were small, and recognition outcomes were unreported. Do not infer the superiority of individual lanes from this one pilot.

## Candidate inventory and next step

The current 756 candidates have complete year data inside 1989–2016, 253 distinct display artist credit strings, and 506/756 (66.9%) in 1995–2009. Exactly 345 have the single catalog label R&B/Soul and 205 Hip-Hop/Rap; these 550 records are 72.8% of the inventory. 755 candidates have one genre label, and all 756 tags are catalog provenance (755 iTunes, one Apple Music), rather than actual sound descriptors.

The library is now much richer than the candidate inventory. Genre/era metadata alone cannot establish matching hooks, groove, mood, vocal interplay or strong song-level fit. Catalog-only rankings should be treated as discovery starting points. The next improvement is source-backed song-level candidate enrichment and targeted curation across the above taste lanes, without inventing acoustic observations or applying genre-only filters. Compare outcomes across prospective rounds before changing the automated ranking policy.
