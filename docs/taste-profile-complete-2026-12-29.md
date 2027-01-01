# Found Music — complete-library taste profile

**Snapshot: December 29, 2026.** This supersedes the screenshot-era taste analysis for new recommendation decisions, while preserving it as a historical analysis. The complete user-provided export is the source of current ownership and playlist preference. See the [export guide](LIBRARY_EXPORT.md), [reproducible profile](../data/taste_profile.json) and [track-level feature table](../data/library_taste_features.csv).

## Subsequent feedback

Round 1 added seven tracks, including two stars (35% acceptance, 10% starred). Round 2 added seven tracks, including three stars (35% acceptance, 15% starred). Round 3 added three tracks, including one star (15% acceptance, 5% starred). Round 4 was initially reported as zero additions; a later screenshot confirmed six saves including one star (30% accepted, 5% starred). Round 5 added five tracks including one star (25% acceptance, 5% starred), with all fifteen remaining tracks confirmed cut. Across the first 100 issued recommendations, 28 confirmed additions include eight stars and 72 are non-additions. After Round 6, the current generated profile includes 1,213 confirmed song items and 186 favorites. The quantitative breakdown below remains the original full-export baseline for comparison. See [round 1](../data/batches/2026-12-29-fast-track-1.json), [round 2](../data/batches/2026-12-29-fast-track-2.json), [round 3](../data/batches/2026-12-29-fast-track-3.json), [round 4](../data/batches/2026-12-29-fast-track-4.json), [round 5](../data/batches/2026-12-31-fast-track-5.json) and [post-export additions](../data/library_updates.csv). The screenshot confirms ownership and stars for seven round-2 songs; issued catalog IDs and ISRCs are representative metadata, not verified exact saved-edition IDs. Duration is left unknown where the batch did not retain it.

The second round reinforces a producer/collaborator-based discovery hypothesis: Nicole's “Make It Hot,” Aaliyah's “We Need A Resolution,” and Dru Hill's “In My Bed (So So Def Mix)” are new stars. The accepted Mýa, 3LW, J-Kwon and A Tribe Called Quest tracks show breadth beyond a single genre. Kurupt's follow-up was cut despite his prior star; all four West Coast candidates this round were cut, so reduce emphasis on that particular cluster without imposing a West Coast or genre blacklist. These are manual fit hypotheses from the outcomes, not acoustic measurements, and cuts do not imply dislike.

Round 3 yielded Blaque’s “808” (star), Teedra Moses’s “Be Your Girl” and Craig David’s “Fill Me In” (adds). All five strongest manual favorite predictions were cut, while the UK garage/R&B wildcard was added. Producer, artist, and rap/R&B collaboration alone do not predict acceptance reliably; these results support more diverse track-level groove and melody hypotheses, not a new genre constraint. Do not assume the cut tracks were disliked or that the 3 accepted songs define the entire library. Reuse the full profile and earlier successful lanes, with more deliberate variation in rhythmic and melodic feel and stronger track-level evidence where available. The three new additions have issued catalog representative IDs rather than verified screenshot edition IDs.

Round 4 initially appeared to be a complete miss, but the subsequent screenshot confirms six saves: The LOX, Donell Jones, Big Punisher, Fabolous (star), G-Unit and Christina Milian. The original zero-addition report is preserved in the manifest; superseding confirmed outcomes replace the corresponding non-addition feedback rows. This supports continued broad use of the established preferences, not an artist-specific restriction.

Round 5 confirms five new saves: Bow Wow, Faith Evans, Bubba Sparxxx, N.O.R.E. and KAYTRANADA (star). The user confirmed all fifteen remaining round-5 tracks were cut, including Sober; its now-playing bar did not demonstrate ownership. Two of six strongest predictions and one of four exploration tracks were accepted, with the exploration track starred. Non-additions do not establish dislike. Copyrighted audio has not been fetched. Catalog IDs for screenshot-confirmed additions are issued recording representatives, not verified exact saved editions. Continue the standing full-profile approach, treating musical similarities and recent feedback as hypotheses and artist/producer connections as supporting evidence rather than sufficient fit.

Round 6 is an event-specific New Year’s Eve selection of 20 new-to-tracked-history tracks; three saves are confirmed: Still Fly (star), Holidae In (star) and It’s a Party (added); the user confirmed the remaining 17 were cut. The two Southern party rap favorites reinforce an existing broader lane, not a permanent holiday or genre filter. The screenshot does not verify exact saved catalog editions, and the Busta Rhymes title differs from the issued edit. The issued catalog metadata remains representative, with Busta duration left blank. Across the first 120 tracks issued, 31 saves include ten stars and 89 cuts (25.8% acceptance). The full profile remains the selection baseline, with celebratory grooves and four-act sequencing for this round only. See [round 6](../data/batches/2026-12-31-fast-track-6.json).

Round 7 is a second New Year’s Eve round by request, with 20 tracks emphasizing groove-forward party rap, rap/R&B and complementary dance/funk crossovers. All feedback is pending; the full library profile remains the standing baseline and event-specific seasoning is temporary. See [round 7](../data/batches/2026-12-31-fast-track-7.json).

Round 8 follows the user’s 8 PM mood clarification: relaxed, soulful, conversational pregame music rather than midnight club energy. Round 7 individual outcomes are still pending; a contextual mismatch is not classified as individual track cuts. All 20 round-8 outcomes are pending. See [round 8](../data/batches/2026-12-31-fast-track-8.json).

## What the model now covers

| Evidence | Coverage |
| --- | ---: |
| Current source song items represented | 1,182 / 1,182 |
| Favorite Songs playlist items | 176 |
| ISRC-grouped recordings or separate unknown-ISRC items | 1,176 |
| Current analysis groups: favorite / other | 176 / 1,000 |
| Exact public catalog IDs resolved | 1,153 / 1,176 (98.0%) |
| Analysis groups with a usable year proxy | 1,159 / 1,176 (98.6%) |
| Analysis groups with a catalog genre | 1,147 / 1,176 (97.5%) |
| Analysis groups with prior sound annotations | 460 / 1,176 (39.1%) |
| Explicit historical feedback / recommendation exposures | 346 / 504 |

All source items are linked to the analysis, including six entries with no public catalog ID. The six repeated ISRC groups remain separate catalog items but are grouped for musical comparisons. Three exclusion families have differing ISRCs; prior musical attributes are withheld where a safe recording-level transfer is not possible. All 491 display artist credits, 831 distinct album names and 447 listed artist names are retained. No song audio, previews or lyrics were fetched.

The [exact lookup snapshot](../data/library_catalog_metadata.csv) and [provenance report](../data/library_catalog_metadata_report.json) are from the US iTunes catalog, retrieved by numeric song ID rather than title search. The [metadata workflow](https://github.com/79cbd8hmgj-wq/Evan-s-Found-Music/actions/runs/52613757753) resolved 1,153 exact song IDs; 23 were unresolved. See Apple's [lookup documentation](https://developer.apple.com/library/archive/documentation/AudioVideo/Conceptual/iTuneSearchAPI/LookupExamples.html) for the catalog method. Catalog release dates can refer to editions and its genre labels sometimes misdescribe a track. For era analysis, retain the prior audited year where present (507 groups), otherwise use the catalog edition date as a proxy (652); leave 17 unknown. The 39 catalog/prior-year disagreements are visible in the feature table. Never use a reissue date as proof of original release eligibility.

Playlist favorites, explicit stars, and the special 14-favorite tier are different signals. The current playlist has 137 historically starred groups and 11 special favorites, 24 historically ordinary owned groups, two prior additions and two groups whose older annotation is not safely transferable. Seven current groups with historical star/special-favorite ratings are outside the current playlist and remain positive historical evidence. A nonfavorite or skipped recommendation is not dislike.

## Executive interpretation

**The strongest preference is not a genre or a particular rapper. It is melodic, rhythmic music with distinctive vocal delivery: especially rap with a sung hook, a smooth or bouncing groove, and memorable vocalist/rapper interplay.** R&B-influenced hip-hop is the clearest expression. The broader collection remains heavily rap-oriented, with substantial later-era hip-hop, pop, R&B and smaller rhythmic/alternative areas. The discovery model should include all of these, instead of copying the most recent favorite or simply returning more songs from the same artist.

### Ownership and favorite concentration by era

| Best available release-year proxy | All groups | Favorite groups | Favorite share |
| --- | ---: | ---: | ---: |
| Before 1989 | 7 | 0 | 0.0% |
| 1989–1994 | 28 | 4 | 14.3% |
| 1995–1999 | 148 | 41 | 27.7% |
| 2000–2004 | 176 | 42 | 23.9% |
| 2005–2009 | 202 | 47 | 23.3% |
| 2010–2014 | 212 | 23 | 10.8% |
| 2015–2016 | 76 | 7 | 9.2% |
| 2017–2019 | 151 | 4 | 2.6% |
| 2020–2024 | 142 | 6 | 4.2% |
| 2025+ | 17 | 2 | 11.8% |
| Unknown | 17 | 0 | 0.0% |

1995–2009 comprises **526/1,176 groups (44.7%) but 130/176 favorites (73.9%)**. The greatest volume of owned groups in any one displayed time bin is 2010–2014, not the era with the greatest favorite rate. 310 groups have a post-2016 year proxy, including 12 favorites. This modern repertoire must inform taste as well. The user's 1989–2016 boundary remains a candidate eligibility rule, not an ownership/taste filter. Some recent catalog dates are reissues, so these era bins are descriptive.

### Genre is supporting evidence, not a gate

Grouped store taxonomy (exact catalog labels also preserved in the JSON):

| Catalog family | Groups | Favorites | Favorite share |
| --- | ---: | ---: | ---: |
| Hip-hop/rap | 782 | 103 | 13.2% |
| R&B/soul | 170 | 44 | 25.9% |
| Pop | 144 | 19 | 13.2% |
| Alternative/rock | 21 | 4 | 19.0% |
| Dance/electronic | 16 | 2 | 12.5% |
| Reggae | 6 | 2 | 33.3% |
| Other catalog labels | 8 | 0 | 0.0% |
| Unknown | 29 | 2 | 6.9% |

Rap accounts for 66.5% of all comparison groups and 58.5% of favorites. R&B comprises 14.5% of groups but 25.0% of favorites. Its favorite rate remains above rap within 1995–2009 (39/133 versus 71/305) and within the other known-year groups (5/37 versus 32/477), although the overall difference is partly explained by era. Small alternative and reggae samples are not reliable genre-wide ratings. Store labels are noisy: for example, a rap song can be assigned Pop or Rock. Favor hybrid musical features, not category labels.

### What actually differentiates favorites

The prior descriptive annotation subset includes 139/176 playlist favorites and 321/1,000 other analysis groups. Coverage is uneven and not representative of every recently added track; these are **signals from observed annotations**, not measured acoustics.

| Characteristic | Annotated favorites | Other annotated tracks | Relative lift |
| --- | ---: | ---: | ---: |
| Melodic hook | 77/139 (55.4%) | 142/321 (44.2%) | 1.25× |
| Rap and sung hook | 56/139 (40.3%) | 80/321 (24.9%) | 1.62× |
| Bouncy | 41/139 (29.5%) | 67/321 (20.9%) | 1.41× |
| Smooth | 31/139 (22.3%) | 52/321 (16.2%) | 1.38× |
| Syncopated | 22/139 (15.8%) | 32/321 (10.0%) | 1.59× |
| Melody + groove | 67/139 (48.2%) | 97/321 (30.2%) | 1.60× |
| Sung rap hook + groove | 39/139 (28.1%) | 42/321 (13.1%) | **2.15×** |

For the combinations, melody means either melodic-hook or rap-and-sung-hook; groove means smooth, bouncy or syncopated. The combined signal remains near twice as common after excluding the exact lead credits Mase, Donell Jones and Fabolous (34/125 versus 42/307). It also persists within 1995–2009 (33/108 versus 30/210) and other known eras (6/31 versus 12/111, a smaller sample). This supports an underlying preference rather than artist-only similarity.

Midtempo is common among both favorites (101/134, 75.4%) and other annotated songs (220/275, 80.0%). High energy is also nearly identical (62/126, 49.2% versus 133/275, 48.4%). Groove and vocal interplay are more useful distinctions than a rigid tempo or energy rule. Harder/multi-rapper songs remain part of the collection; their lower annotation-level favorite association is not a veto.

### Artist breadth

Exact display credits, not complete performer identity counts:

| Artist | Owned items | Playlist favorites | Favorite share |
| --- | ---: | ---: | ---: |
| Mase | 30 | 12 | 40.0% |
| Donell Jones | 11 | 6 | 54.5% |
| Fabolous | 10 | 6 | 60.0% |
| Ludacris | 12 | 3 | 25.0% |
| J. Cole | 10 | 3 | 30.0% |
| Nas | 9 | 3 | 33.3% |
| Ciara | 6 | 3 | 50.0% |
| Sean Paul | 6 | 3 | 50.0% |
| HEWGOE | 5 | 3 | 60.0% |
| Big Punisher | 7 | 2 | 28.6% |
| Drake | 22 | 2 | 9.1% |
| Kanye West | 19 | 2 | 10.5% |
| BigBabyDrake | 18 | 0 | 0.0% |
| The Notorious B.I.G. | 17 | 0 | 0.0% |

The overall item favorite rate is 14.9%. Mase is the biggest individual favorite anchor; Fabolous and Donell Jones are exceptionally concentrated, and the much newer HEWGOE signal is notable but small (only five entries). The three largest favorite lead credits account for only 24 of 176 playlist items, so most favorites are elsewhere. Big Pun's role as the user's favorite rapper is not contradicted by playlist counts. Catalog presence, performer preference and favorite individual songs measure different things. Explicit guest credits provide broader routes: e.g. Fabolous appears in six explicitly featured title credits, four of them favorites; Lil Wayne in 15 with four favorites, Akon in ten with three, Ashanti in five with three. These counts are text-parsed and miss unlisted or differently billed collaborators.

## Sourcing guidance from the whole collection

The following are overlapping, descriptive taste routes. Examples are **already owned**, not next-round recommendations. Their playlist/historical status can be checked from the feature table.

| Lane | Evidence and examples |
| --- | --- |
| Polished rap/R&B crossover | Primary preference: sung rap hooks and groove. Mase – What You Want; Fabolous – Throw It In the Bag; Eve – Gangsta Lovin'; Nas – You Owe Me. |
| Smooth and rhythmic R&B | Donell Jones – U Know What's Up; Ciara – Promise; Lloyd – Southside; Ashanti – Rock Wit U. |
| Soulful/sample-led or funky rap | AZ – Sugar Hill; Mase – Feel So Good; 2Pac – Changes; The Roots – You Got Me. |
| Rhythmic pop, dancehall, dance | Nina Sky – Move Ya Body; Sean Paul – Like Glue; Nelly Furtado – Promiscuous; Rihanna – Diamonds; Robin Schulz – Sugar. |
| Late-2000s/2010s melodic and reflective crossover | Wale – Lotus Flower Bomb; J. Cole – Nobody's Perfect; Bryson Tiller – Exchange (owned); Nelly Furtado – Say It Right. |
| Harder/lyrical rap | Big Pun – Twinz; AZ – Sosa; J. Cole – Rich N****z; ScHoolboy Q – Str8 Ballin. Not every track needs sung vocals. |
| Alternative/rock and pop crossover | Gorillaz – Feel Good Inc.; Bastille – Pompeii; OneRepublic – All the Right Moves; Limp Bizkit – N 2 Gether Now. |
| Later contemporary hip-hop | HEWGOE – 24 BAR$ and 762's; Sleepy Hallow – 2 Fake; Cordae – Back on the Road. These are actual current favorites with later catalog dates. They represent an additional source of taste context, but their specific acoustic characteristics are not established by metadata. Find eligible older connections rather than recommending post-2016 releases. |

This eighth context lane is added because the complete export revealed substantial newer music, not because a genre label uniquely describes the preference. Do not retrofit unverified sonic tags onto those artists. Recognition, forgotten status, and discovery lanes remain distinct from these musical hypotheses.

## How to use this profile for recommendations

**Standing user requirement (confirmed after round 3): every recommendation round must draw from the entire established taste profile and full current library, including the favorite playlist, long-standing preference anchors, and historical outcomes. Recent additions and cuts refine this baseline but never replace it or create genre, artist, or era sub-window restrictions. Evaluate the whole profile before selecting, not just the newest feedback.**

- Exclude all current catalog IDs/ISRCs and title/artist aliases, historical-only tracks, and all previously surfaced songs.
- Source across artists and the entire musical repertoire, including collaborations, deeper cuts, familiar songs and unrecognized artists. Use 1989–2016 as the only hard musical-discovery boundary, subject to recording identity/ownership restrictions.
- Compare each candidate to concrete songs from multiple lanes. Prefer verified track-level vocal, groove, instrumentation or hook connections where available. Use catalog metadata and preferred era softly; never assume all an artist's music is equally suited.
- Learn from the 176 playlist favorites, special-favorite tiers, explicit recommendation outcomes and ordinary ownership separately. Preserve recognition, star/add and skip status; never create synthetic feedback.
- The remaining annotation gap is acknowledged: 716 of 1,176 groups lack prior sonic descriptions. Continue targeted evidence enrichment as candidates are sourced, rather than claiming the catalog has measured BPM, key, acoustic embeddings or sound signatures. No automatic scoring retraining is claimed by generating this report.

## Reproduction

```bash
python scripts/build_taste_profile.py
python scripts/validate_data.py
python scripts/validate_reviewed_candidates.py
```

The profile script verifies the catalog source and metadata hashes, links every source item to exactly one ISRC/item group, preserves favorites, and writes the feature table and JSON deterministically. The complete data can be used without repeating the catalog lookup. The optional read-only metadata workflow can refresh the public-ID snapshot after a future export.
