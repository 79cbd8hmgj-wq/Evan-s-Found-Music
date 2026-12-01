"""Read-only metadata coverage pilot. Raw successful responses are cached."""
import argparse
import hashlib
import json
import re
import time
import unicodedata
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError


def norm(value):
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFKC", value).casefold().replace("’", "'")))


def match_recording(title, artist, records):
    # Exact normalized title and complete credit or primary artist; ambiguous
    # recording IDs are never resolved by arbitrary search-result order.
    wanted = norm(title)
    matches = {}
    for r in records:
        credits = r.get("artist-credit", [])
        if not credits:
            continue
        names = norm(" ".join(c.get("name", "") for c in credits))
        primary = norm(credits[0].get("name", ""))
        if norm(r.get("title", "")) == wanted and norm(artist) in (names, primary) and r.get("id"):
            matches[r["id"]] = r
    return next(iter(matches.values())) if len(matches) == 1 else None


def acoustic_features(data):
    fields = {"bpm": ("rhythm", "bpm"), "danceability": ("rhythm", "danceability"),
              "onset_rate": ("rhythm", "onset_rate"), "loudness": ("lowlevel", "average_loudness"),
              "key": ("tonal", "key_key"), "scale": ("tonal", "key_scale")}
    return {key: data[group][field] for key, (group, field) in fields.items()
            if isinstance(data.get(group), dict) and data[group].get(field) is not None}


LB_ALGORITHM = "session_based_days_9000_session_300_contribution_5_threshold_15_limit_50_skip_30"


def similar_recordings(data, seed, limit=10):
    if not isinstance(data, list):
        return []
    unique = {}
    for row in data:
        if not isinstance(row, dict):
            continue
        mid = row.get("recording_mbid")
        score = row.get("score")
        if not mid or mid == seed or not isinstance(score, (int, float)):
            continue
        if mid not in unique or score > unique[mid]["score"]:
            unique[mid] = row
    return sorted(unique.values(), key=lambda r: (-r["score"], r["recording_mbid"]))[:limit]


class Client:
    def __init__(self, cache):
        self.cache = Path(cache)
        self.cache.mkdir(parents=True, exist_ok=True)
        self.last = {}

    def get(self, url):
        path = self.cache / (hashlib.sha256(url.encode()).hexdigest() + ".json")
        if path.exists():
            return json.loads(path.read_text())
        host = url.split("/")[2]
        time.sleep(max(0, 1.1 - (time.monotonic() - self.last.get(host, 0))))
        self.last[host] = time.monotonic()
        try:
            with urlopen(Request(url, headers={"User-Agent": "FoundMusicResearch/1.0 (https://github.com/79cbd8hmgj-wq/Evan-s-Found-Music)", "Accept": "application/json"}), timeout=8) as response:
                result = {"status": response.status, "data": json.load(response)}
        except HTTPError as exc:
            result = {"status": exc.code, "error": str(exc)}
        except (URLError, TimeoutError, ValueError, OSError) as exc:
            result = {"status": None, "error": str(exc)}
        if result["status"] in (200, 404):
            temp = path.with_suffix(".tmp")
            temp.write_text(json.dumps(result))
            temp.replace(path)
        return result


def run(sample, cache, output):
    client = Client(cache)
    rows = []
    for item in sample:
        title, artist = item["title"], item["artist"]
        # Escape Lucene quoted literal characters.
        quote = lambda v: '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
        query = "recording:" + quote(title) + " AND artist:" + quote(artist)
        mb = client.get("https://musicbrainz.org/ws/2/recording?" + urlencode({"query": query, "fmt": "json", "limit": 25}))
        candidates = mb.get("data", {}).get("recordings", [])
        match = match_recording(title, artist, candidates)
        row = {**item, "musicbrainz_status": mb["status"], "search_count": len(candidates),
               "match": None, "candidate_ids": [r.get("id") for r in candidates], "acoustics": {}, "tags": []}
        if match:
            mid = match["id"]
            row["match"] = {"id": mid, "title": match["title"], "artist_credit": match["artist-credit"],
                            "first_release_date": match.get("first-release-date")}
            row["tags"] = match.get("tags", [])
            ac = client.get("https://acousticbrainz.org/api/v1/" + mid + "/low-level")
            row["acoustic_status"] = ac["status"]
            row["acoustics"] = acoustic_features(ac.get("data", {}))
            lb = client.get("https://labs.api.listenbrainz.org/similar-recordings/json?" + urlencode({"recording_mbids": mid, "algorithm": LB_ALGORITHM}))
            row["listenbrainz_status"] = lb["status"]
            row["similar_recordings"] = similar_recordings(lb.get("data"), mid)
            row["similarity_algorithm"] = LB_ALGORITHM
        rows.append(row)
        Path(output).write_text(json.dumps(rows, indent=2, ensure_ascii=False))
        print(json.dumps(row, ensure_ascii=False), flush=True)
    print(json.dumps({"sample": len(rows), "search_success": sum(r["musicbrainz_status"] == 200 for r in rows),
                      "unique_matches": sum(bool(r["match"]) for r in rows),
                      "release_dates": sum(bool(r["match"] and r["match"]["first_release_date"]) for r in rows),
                      "acoustic_coverage": sum(bool(r["acoustics"]) for r in rows),
                      "tag_coverage": sum(bool(r["tags"]) for r in rows),
                      "similarity_coverage": sum(bool(r.get("similar_recordings")) for r in rows)}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", default="data/research/metadata-pilot-40.json")
    parser.add_argument("--cache", default=".metadata-cache")
    parser.add_argument("--output", default="metadata-pilot-results.json")
    args = parser.parse_args()
    run(json.loads(Path(args.sample).read_text()), args.cache, args.output)
