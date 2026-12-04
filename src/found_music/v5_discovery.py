"""Read-only candidate staging. No live issuance or exposure ledger writes."""
from __future__ import annotations
import re
from dataclasses import dataclass, replace
from urllib.parse import urlparse
from .models import Track, normalize_title
from .diversity import artist_credits
from .v5 import Profile, TasteModel

@dataclass(frozen=True)
class Candidate:
    profile: Profile
    sound_source: str = ""
    discovery_method: str = "catalog"

@dataclass(frozen=True)
class Staged:
    candidate: Candidate
    score: float
    coverage: float

def recording_keys(profile: Profile) -> set[str]:
    title = re.sub(r"\s*[\[(][^\])]*(?:remix|radio edit|radio mix|clean|explicit|remaster|extended version|album version)[^\])]*[\])]", "", profile.title, flags=re.I)
    return set(Track(title, profile.artist).alias_keys) | set(Track(profile.title, profile.artist).alias_keys)

def has_source(value: str) -> bool:
    url = urlparse(value)
    return url.scheme in {"http", "https"} and bool(url.hostname)

def stage(model: TasteModel, candidates: list[Candidate], exclusions: list[Profile], *, limit: int = 20) -> list[Staged]:
    if limit < 1:
        raise ValueError("limit must be positive")
    blocked = set().union(*(recording_keys(p) for p in exclusions))
    scored = []
    for candidate in candidates:
        p = candidate.profile
        if not p.title.strip() or not p.artist.strip() or recording_keys(p) & blocked:
            continue
        effective = p if has_source(candidate.sound_source) else replace(p, descriptors=(), tempo="", energy="")
        scored.append(Staged(candidate, model.score(effective), model.coverage(effective)))
    scored.sort(key=lambda x: (-x.score, -x.coverage, x.candidate.profile.artist.casefold(), x.candidate.profile.title.casefold()))
    result = []
    credits = set()
    for item in scored:
        p = item.candidate.profile
        names = artist_credits(Track(p.title, p.artist))
        keys = recording_keys(p)
        if names & credits or keys & blocked:
            continue
        result.append(item)
        credits.update(names)
        blocked.update(keys)
        if len(result) == limit:
            break
    return result
