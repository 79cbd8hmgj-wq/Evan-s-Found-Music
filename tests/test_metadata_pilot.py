from found_music.metadata_pilot import match_recording, acoustic_features

def record(id, title, artist, **extra):
    return {"id": id, "title": title, "artist-credit": [{"name": artist}], **extra}

def test_title_collision_rejected():
    assert match_recording("Music", "Erick Sermon", [record("wrong", "Music", "Madonna")]) is None

def test_ambiguous_versions_not_silently_selected():
    assert match_recording("Music", "Erick Sermon", [record("a", "Music", "Erick Sermon"), record("b", "Music", "Erick Sermon")]) is None

def test_unique_normalized_match():
    assert match_recording("Can’t Stop Me", "Jadakiss", [record("a", "Can't Stop Me", "Jadakiss")])["id"] == "a"

def test_missing_features_not_zero_filled():
    assert acoustic_features({}) == {}
    assert acoustic_features({"rhythm":{"bpm":105}}) == {"bpm":105}
