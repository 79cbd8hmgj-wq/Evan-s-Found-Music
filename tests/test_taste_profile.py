import csv
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("build_taste_profile", ROOT / "scripts/build_taste_profile.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_every_export_item_represented_and_profile_reproducible(tmp_path):
    data = ROOT / "data"
    with (data / "library_export.csv").open(newline="", encoding="utf-8") as stream:
        items = list(csv.DictReader(stream))
    if (data / "library_updates.csv").exists():
        with (data / "library_updates.csv").open(newline="", encoding="utf-8") as stream:
            items.extend(csv.DictReader(stream))
    features = tmp_path / "features.csv"
    output = tmp_path / "profile.json"
    profile = module.build(data, features, output)
    with features.open(newline="", encoding="utf-8") as stream:
        groups = list(csv.DictReader(stream))
    linked = [item_id for group in groups for item_id in group["export_item_ids"].split("|")]
    assert len(linked) == len(items)
    assert set(linked) == {r["export_item_id"] for r in items}
    favorite_ids = {r["export_item_id"] for r in items if r["favorite_playlist"] == "1"}
    assert profile["counts"]["favorite_playlist_items"] == len(favorite_ids)
    assert all((group["favorite_playlist"] == "1") ==
               bool(set(group["export_item_ids"].split("|")) & favorite_ids) for group in groups)
    assert profile["counts"]["source_song_items"] == len(items)
    assert sum(r["items"] for r in profile["eras"]) == len(groups)
    assert sum(r["items"] for r in profile["catalog_genre_families"]) == len(groups)
    old = (features.read_bytes(), output.read_bytes())
    module.build(data, features, output)
    assert old == (features.read_bytes(), output.read_bytes())
