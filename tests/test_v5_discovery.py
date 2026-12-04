from found_music.v5 import Profile, TasteModel
from found_music.v5_discovery import stage, Candidate

def model():
    return TasteModel.fit([
        Profile("a", "A", descriptors=("smooth",), preference="star"),
        Profile("b", "B", descriptors=("rough",), preference="owned"),
    ])

def candidate(title, artist, descriptors=(), source=""):
    return Candidate(Profile(title, artist, 2000, descriptors=descriptors), source)

def test_owned_and_seen_recording_variants_excluded():
    rows = [candidate("Song (Radio Edit)", "A"), candidate("Other (Remix)", "B"),
            candidate("New", "C", ("smooth",), "https://example.org/review")]
    result = stage(model(), rows, [Profile("Song", "A"), Profile("Other", "B")])
    assert [r.candidate.profile.title for r in result] == ["New"]

def test_evidence_backed_sound_outranks_unsupported_claim():
    rows = [candidate("Unsupported", "B", ("smooth",)),
            candidate("Supported", "C", ("smooth",), "https://example.org/review")]
    result = stage(model(), rows, [])
    assert [r.candidate.profile.title for r in result] == ["Supported", "Unsupported"]
    assert result[1].coverage == 0

def test_shared_credit_cap_and_no_hard_era_gate():
    rows = [candidate("New (feat. Guest)", "A", ("smooth",), "https://example.org/a"),
            Candidate(Profile("Another", "Guest", 2022, descriptors=("smooth",)), "https://example.org/b"),
            Candidate(Profile("Recent", "C", 2024, descriptors=("smooth",)), "https://example.org/c")]
    result = stage(model(), rows, [])
    assert len(result) == 2
    assert any(r.candidate.profile.year == 2024 for r in result)
