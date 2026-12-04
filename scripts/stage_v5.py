"""Stage candidates for review, never issue or mutate a recommendation batch."""
import argparse
import csv
import json
from found_music.v5 import TasteModel, read_profiles, from_catalog
from found_music.v5_discovery import Candidate, stage

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audit", default="data/library_audit.csv")
    parser.add_argument("--library", default="data/library.csv")
    parser.add_argument("--feedback", default="data/feedback.csv")
    parser.add_argument("--seen", default="data/seen_recommendations.csv")
    parser.add_argument("--candidates", default="data/candidates.csv")
    parser.add_argument("--size", type=int, default=20)
    args = parser.parse_args()
    audit = read_profiles(args.audit, audit=True)
    model = TasteModel.fit(audit)
    exclusions = audit + read_profiles(args.library) + read_profiles(args.feedback) + read_profiles(args.seen)
    with open(args.candidates, encoding="utf-8-sig", newline="") as stream:
        candidates = [Candidate(from_catalog(row), row.get("sound_source", ""),
                                row.get("discovery_method", "catalog"))
                      for row in csv.DictReader(stream)]
    staged = stage(model, candidates, exclusions, limit=args.size)
    print(json.dumps({"status": "experimental-not-issued", "input_count": len(candidates),
                      "requested_size": args.size, "selected_count": len(staged),
                      "tracks": [{"title": x.candidate.profile.title,
                                  "artist": x.candidate.profile.artist,
                                  "score": x.score, "coverage": x.coverage,
                                  "source": x.candidate.sound_source,
                                  "method": x.candidate.discovery_method} for x in staged]},
                     indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
