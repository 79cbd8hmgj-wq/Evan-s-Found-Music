# Musical taste analysis — 2026-12-04

Source: data/library_audit.csv blob 2e491fe38924053500bf6b4d1871e79574b28c0d; data/feedback.csv (300 records). No changes to scoring.

## Method
Compare favorite (14) + star (128) with owned (301); added (56) separately. For descriptors use nonempty descriptor profiles: 132 preferred, 272 owned, 54 added. Missing profiles excluded, individual unlisted tags not necessarily absent in audio. For genres use nonempty genres (142 preferred, 293 owned). For era use known years (142 preferred, 299 owned). Count exact pipe-separated tokens once per row. Lift = (preferred count / preferred eligible) / (owned count / owned eligible). Descriptive associations, not causal or validated predictors. Feedback overlaps library; do not pool as independent observations. 

## Counts
| Descriptor | Favorite | Star | Added | Owned |
|---|---:|---:|---:|---:|
| melodic-hook | 9 | 62 | 25 | 111 |
| rap-and-sung-hook | 7 | 48 | 24 | 52 |
| smooth | 5 | 26 | 13 | 37 |
| bouncy | 5 | 32 | 6 | 53 |
| sample-driven | 3 | 23 | 9 | 39 |
| syncopated | 3 | 16 | 3 | 29 |
| funky | 3 | 8 | 4 | 21 |
| soulful | 0 | 8 | 4 | 1 |
| multi-rapper | 0 | 13 | 4 | 61 |
| aggressive | 0 | 2 | 1 | 22 |
| repetitive-hook | 0 | 6 | 3 | 28 |
| bass-heavy | 0 | 8 | 1 | 27 |
| atmospheric | 0 | 5 | 2 | 22 |

Genre counts preferred/added/owned: hip-hop 87/41/197; R&B 36/16/56; R&B crossover 33/21/36; contemporary R&B 18/11/23; hip-hop crossover 20/2/20; east coast rap 19/10/39; west coast rap 3/2/16; trap 4/1/14. Tokens overlap; do not sum as disjoint genres.

Era counts preferred/added/owned: 1995–99 32/19/35; 2000–04 33/22/49; 2005–09 39/7/71; 2010–14 20/6/50; 2015–19 8/2/69; 2020–24 5/0/15; 2025–26 2/0/2; 1990–94 3/0/5; 1985–89 0/0/2; 1975–79 0/0/1; unknown 0/0/2. 104/142 preferred and 48/56 added fall in 1995–2009. 9/14 favorites date to 1995–99. No hard era cutoff.

Energy preferred/added/owned: high 61/14/129; moderate 57/29/103; low 7/4/12; unknown 17/9/57. Tempo: midtempo 102/39/195; upbeat 22/1/36; slow 9/7/13; unknown 9/9/57. Neither should dominate.

Exact primary artist string: Mase 10 preferred of 21, Fabolous 6/7, Donell Jones 3/6, 50 Cent 1/13, Kendrick Lamar 0/8. Artist aliases and collaborations not fully reconciled. Removing exact Mase primary artist rows still leaves 53/132 preferred vs 52/293 owned with rap-and-sung-hook (all group rows denominator, missing included for this sensitivity comparison). Avoid interpreting ownership as dislike.

## Feedback
131 star, 57 added, 14 favorite, 98 skipped; no explicit rejected rows. 202/300 positive feedback rows, not independent library additions or future conversion estimate. Feedback tags largely workflow markers. Genre counts: hip-hop/rap 117 positive /40 skipped; R&B/soul 47/21; contemporary R&B 23/14; east coast rap 22/3; hardcore rap 19/4. Overlapping legacy categories; no reliable negative acoustic labels. Mase has three skips, Fabolous two. No artist immunity.

## V5 hypotheses
Prioritize rap-and-sung-hook, R&B crossover, smooth/bouncy grooves, melody and sample-driven production. Use era as soft prior; artist as bounded supporting evidence. Avoid counting correlated tags as independent evidence. Downweight aggressive and repetitive hooks only relative to preference baseline, not hard rejection. Shrink rare feature effects, handle unknowns neutrally, keep candidate/exposure exclusions and diversify artists. Compare with V4 using held-out historical feedback with time or grouped splits and no feedback leakage; separately report candidate discovery coverage and ranking metrics. Candidate pool's sparse metadata may limit transfer. No validated predictive weights yet. No additional data collection required before prototyping.

Limitations: provisional descriptors, non-random exposure, potential annotation bias from visible preferences, small favorite group, incomplete metadata, no listening frequency, feedback overlap, exact-string artist grouping. No acoustic verification or live testing performed.
