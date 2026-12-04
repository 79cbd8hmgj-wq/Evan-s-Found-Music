# V5 exploratory weight calibration — 2026-12-04
Library audit blob: 2e491fe38924053500bf6b4d1871e79574b28c0d. 443 rows: 142 favorite/star vs 301 owned; 56 added excluded. Owned is a comparison class, not negative feedback.
## Method
Five folds assigned by unsigned FNV-1a hash modulo five of record_id or lowercase exact artist credit. Fit on four folds, evaluate on fifth. Feature families: genre tokens, musical descriptor tokens, five-year era, tempo, energy, exact primary artist. For each family, training baseline p is preferred fraction among rows with nonempty family. For token with positive count P and comparison count N, effect = log((P+12p)/(N+12(1-p))) - log(p/(1-p)). Average token effects within family; empty family contributes zero. Unseen tokens contribute zero. Weighted sum of family effects. Report unweighted mean fold AUC and preferred fraction in top ceil(20% of fold) ranked tracks; ties broken by record ID for top fraction, half credit for AUC. Candidate configurations preselected for this exploratory comparison; no independent final test set. 
## Results
| Model | Weights (genre, descriptors, era, tempo, energy, artist) | Track AUC | Track top20 | Artist AUC | Artist top20 |
|---|---|---:|---:|---:|---:|
| Era | 0,0,1,0,0,0 | .641 | .532 | .633 | .518 |
| Genre | 1,0,0,0,0,0 | .586 | .368 | .601 | .413 |
| Metadata | 1,0,1,0,0,0 | .647 | .465 | .652 | .464 |
| Sound | 0,1,0,0,0,0 | .646 | .530 | .662 | .546 |
| Combined | 1,2,1,.25,.25,.5 | .687 | .518 | .691 | .544 |
| No artist | 1,2,1,.25,.25,0 | .676 | .553 | .691 | .544 |
| Metadata + artist | 1,0,1,0,0,.5 | .667 | .487 | .652 | .464 |

Baseline preferred fraction 142/443=.3205. Track folds (size, positives): (90,28),(93,34),(87,30),(80,20),(93,30). Artist folds: (78,21),(87,41),(93,20),(90,29),(95,31).
## Decision
Prototype no-artist combined weights first, keep bounded artist variant as comparison. These are relative multipliers on learned smoothed effects, not percentage contributions or final optimal weights. No production change. Current candidates.csv: 804 rows, 804 nonempty genre fields, 803 itunes-catalog and 1 apple-music-catalog tag; no sound descriptor, tempo or energy columns. Do not mistake catalog markers for musical tags. Metadata-only fallback can rank provisionally but full V5 needs compatible candidate features or new sound-informed retrieval. No further library enrichment required. Preserve recording/exposure exclusions and diversity guardrails.
## Limitations
Exploratory cross-validation, model selection on same folds, annotation bias, exact artist strings not canonical artist IDs, preference not dislike, no chronological historical feedback test, no V4 implementation comparison, no live recommendation test. No repository test suite run or production code changed. 
