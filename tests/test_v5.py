import pytest

from found_music.v5 import Profile, TasteModel, from_catalog


def trained():
    return TasteModel.fit([
        Profile("a", "Artist A", 1999, ("hip-hop",), ("smooth",), preference="star"),
        Profile("b", "Artist B", 1999, ("hip-hop",), ("aggressive",), preference="owned"),
    ])


def test_learned_sound_ranks_preferred_attribute_higher():
    model = trained()
    assert model.score(Profile("x", "Unknown", descriptors=("smooth",))) > model.score(
        Profile("y", "Unknown", descriptors=("aggressive",)))


def test_unknown_fields_are_neutral():
    assert trained().score(Profile("x", "Unknown")) == 0


def test_catalog_markers_are_not_sound_features():
    row = {"title": "x", "artist": "Unknown", "tags": "itunes-catalog", "genres": "Hip-Hop/Rap"}
    profile = from_catalog(row)
    assert profile.descriptors == ()
    assert profile.genres == ("hip-hop",)


def test_default_model_does_not_reward_artist_identity():
    model = trained()
    assert model.score(Profile("x", "Artist A")) == model.score(Profile("x", "Artist B"))


def test_repeated_tokens_do_not_amplify_score():
    model = trained()
    assert model.score(Profile("x", "Unknown", descriptors=("smooth",))) == pytest.approx(
        model.score(Profile("x", "Unknown", descriptors=("smooth", "smooth"))))


def test_single_class_training_rejected():
    with pytest.raises(ValueError):
        TasteModel.fit([Profile("x", "A", preference="owned")])


def test_added_rows_excluded_from_calibration():
    a = Profile("a", "A", descriptors=("smooth",), preference="star")
    b = Profile("b", "B", descriptors=("rough",), preference="owned")
    extra = Profile("c", "C", descriptors=("rough",), preference="added")
    target = Profile("x", "X", descriptors=("rough",))
    assert TasteModel.fit([a, b]).score(target) == TasteModel.fit([a, b, extra]).score(target)
