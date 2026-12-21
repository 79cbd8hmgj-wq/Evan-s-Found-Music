from found_music.models import Track
from found_music.diversity import genre_repetition_penalty, recommend_relevance_batch

def test_genre_repetition_increases_smoothly():
    rap = Track("A", "Artist", 2005, ("Hip-Hop/Rap",))
    assert genre_repetition_penalty(rap, []) == 0
    assert 0 < genre_repetition_penalty(rap, [rap]) < genre_repetition_penalty(rap, [rap, rap])

def test_unrelated_genre_is_not_penalized():
    pop = Track("A", "Artist", 2005, ("Pop",))
    rap = Track("B", "Other", 2005, ("Hip-Hop/Rap",))
    assert genre_repetition_penalty(pop, [rap]) == 0

def test_genre_aliases_count_as_same_family():
    rap = Track("A", "Artist", 2005, ("Hip-Hop/Rap",))
    alias = Track("B", "Other", 2005, ("East Coast Rap",))
    assert genre_repetition_penalty(alias, [rap]) > 0

def test_single_genre_pool_can_fill_batch():
    songs = [Track(str(i), "Artist " + str(i), 2005, ("Pop",)) for i in range(5)]
    batch, _ = recommend_relevance_batch(songs, [], [], [], [], batch_size=5)
    assert len(batch) == 5
