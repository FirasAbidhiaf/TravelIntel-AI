from src.storage.raw_storage import RawStorage


def test_raw_file_saved(tmp_path):

    source = tmp_path / "offers.csv"

    source.write_text(
        "id,price\nB001,12.99",
        encoding="utf-8"
    )

    storage = RawStorage(tmp_path / "raw")

    destination = storage.save(
        "supplier_a",
        source
    )

    assert destination.exists()
    assert destination.suffix == ".csv"


def test_raw_content_preserved(tmp_path):

    source = tmp_path / "offers.json"

    source.write_text(
        '{"id": "B001", "cost": 12.99}',
        encoding="utf-8"
    )

    storage = RawStorage(tmp_path / "raw")

    destination = storage.save(
        "supplier_b",
        source
    )

    assert destination.read_bytes() == source.read_bytes()


def test_raw_files_not_overwritten(tmp_path):

    source = tmp_path / "offers.csv"

    source.write_text(
        "id,price\nB001,12.99",
        encoding="utf-8"
    )

    storage = RawStorage(tmp_path / "raw")

    first = storage.save("supplier_a", source)

    second = storage.save("supplier_a", source)

    assert first != second
    assert first.exists()
    assert second.exists()
