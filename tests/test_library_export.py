import csv

from found_music.io import read_tracks
from found_music.models import Track, library_key_set


def test_export_aliases_extend_exclusions_without_duplicating_tracks(tmp_path):
    library = tmp_path / "library.csv"
    with library.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, ["title", "artist", "record_id"])
        writer.writeheader()
        writer.writerow({"title": "First Track", "artist": "Artist", "record_id": "1"})
    export = tmp_path / "library_export.csv"
    with export.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, ["title", "artist", "record_id"])
        writer.writeheader()
        writer.writerow({"title": "First Track (Radio Edit)", "artist": "Artist", "record_id": "1"})
    tracks = read_tracks(library)
    assert len(tracks) == 1
    assert Track("First Track (Radio Edit)", "Artist").alias_keys <= library_key_set(tracks)
    # Source exports do not change the behavior of unrelated feedback inputs.
    other = tmp_path / "other.csv"
    other.write_bytes(library.read_bytes())
    assert read_tracks(other) == [Track("First Track", "Artist")]
