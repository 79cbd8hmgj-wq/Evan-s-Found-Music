"""Experimental library-trained scorer; does not serve or record recommendations."""
from __future__ import annotations

import csv
import math
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Mapping

FAMILIES = ("genres", "descriptors", "era", "tempo", "energy", "artist")
DEFAULT_WEIGHTS = (1.0, 2.0, 1.0, 0.25, 0.25, 0.0)
ARTIST_WEIGHTS = (1.0, 2.0, 1.0, 0.25, 0.25, 0.5)
CATALOG_GENRES = {"hip-hop/rap": "hip-hop", "r&b/soul": "r&b",
                  "rap": "hip-hop", "dirty south": "southern rap"}


def tokens(value: str) -> tuple[str, ...]:
    return tuple(sorted({x.strip().lower() for x in value.split("|") if x.strip()}))


def year_value(value: str) -> int | None:
    try:
        year = int(value)
        return year if 1900 <= year <= 2100 else None
    except (ValueError, TypeError):
        return None


@dataclass(frozen=True)
class Profile:
    title: str
    artist: str
    year: int | None = None
    genres: tuple[str, ...] = ()
    descriptors: tuple[str, ...] = ()
    tempo: str = ""
    energy: str = ""
    preference: str = ""

    def features(self) -> tuple[tuple[str, ...], ...]:
        return (
            tokens("|".join(self.genres)),
            tokens("|".join(self.descriptors)),
            (str(self.year // 5 * 5),) if self.year else (),
            tokens(self.tempo),
            tokens(self.energy),
            tokens(self.artist.lower()),
        )


def from_audit(row: Mapping[str, str]) -> Profile:
    return Profile(row["title"], row["artist"], year_value(row.get("year", "")),
                   tokens(row.get("genres", "")),
                   tokens(row.get("musical_characteristics", "")),
                   row.get("tempo", ""), row.get("energy", ""), row.get("preference", ""))


def from_catalog(row: Mapping[str, str]) -> Profile:
    genres = tuple(sorted({CATALOG_GENRES.get(x, x) for x in tokens(row.get("genres", ""))}))
    # Legacy tags are provenance, not standardized musical characteristics.
    return Profile(row["title"], row["artist"], year_value(row.get("year", "")),
                   genres, tokens(row.get("musical_characteristics", "")),
                   row.get("tempo", ""), row.get("energy", ""))


def read_profiles(path: str | Path, *, audit: bool = False) -> list[Profile]:
    convert = from_audit if audit else from_catalog
    with open(path, encoding="utf-8-sig", newline="") as stream:
        return [convert(row) for row in csv.DictReader(stream)]


@dataclass(frozen=True)
class TasteModel:
    effects: tuple[Mapping[str, float], ...]
    weights: tuple[float, ...] = DEFAULT_WEIGHTS

    @classmethod
    def fit(cls, profiles: Iterable[Profile], *, weights=DEFAULT_WEIGHTS,
            smoothing: float = 12.0) -> TasteModel:
        weights = tuple(weights)
        if len(weights) != len(FAMILIES) or any(not math.isfinite(w) or w < 0 for w in weights):
            raise ValueError("Expected six finite nonnegative weights")
        if not math.isfinite(smoothing) or smoothing <= 0:
            raise ValueError("Smoothing must be positive")
        groups = [Counter() for _ in FAMILIES]
        counts = [[Counter(), Counter()] for _ in FAMILIES]
        classes = Counter()
        for profile in profiles:
            if profile.preference not in {"favorite", "star", "owned"}:
                continue
            label = int(profile.preference != "owned")
            classes[label] += 1
            for i, family in enumerate(profile.features()):
                if family:
                    groups[i][label] += 1
                    counts[i][label].update(set(family))
        if not classes[0] or not classes[1]:
            raise ValueError("Training requires preferred and owned comparison records")
        effects = []
        for group, (negative, positive) in zip(groups, counts):
            if not group[0] or not group[1]:
                effects.append({})
                continue
            p = group[1] / (group[0] + group[1])
            baseline = math.log(p / (1 - p))
            effects.append({t: math.log((positive[t] + smoothing * p) /
                                       (negative[t] + smoothing * (1 - p))) - baseline
                            for t in positive.keys() | negative.keys()})
        return cls(tuple(effects), weights)

    def contributions(self, profile: Profile) -> dict[str, float]:
        result = {}
        for name, family, table, weight in zip(FAMILIES, profile.features(),
                                               self.effects, self.weights):
            result[name] = weight * sum(table.get(t, 0.0) for t in family) / len(family) if family else 0.0
        return result

    def score(self, profile: Profile) -> float:
        return sum(self.contributions(profile).values())

    def coverage(self, profile: Profile) -> float:
        """Fraction of configured weight with at least one learned feature; not probability."""
        total = sum(self.weights)
        return sum(w for w, family, table in zip(self.weights, profile.features(), self.effects)
                   if any(t in table for t in family)) / total if total else 0.0
