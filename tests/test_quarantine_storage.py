import json

from src.storage.quarantine_storage import QuarantineStorage


def test_rejected_records_saved(tmp_path):

    storage = QuarantineStorage(
        tmp_path / "quarantine"
    )

    rejected = [
        {
            "offer_id": "OFF004",
            "errors": "Invalid data allowance"
        }
    ]

    destination = storage.save(rejected)

    assert destination is not None
    assert destination.exists()

    payload = json.loads(
        destination.read_text(encoding="utf-8")
    )

    assert payload["rejected_count"] == 1
    assert payload["records"] == rejected
    assert "batch_id" in payload
    assert "created_at" in payload


def test_empty_quarantine(tmp_path):

    storage = QuarantineStorage(
        tmp_path / "quarantine"
    )

    result = storage.save([])

    assert result is None

    assert not (tmp_path / "quarantine").exists()


def test_unique_quarantine_batches(tmp_path):

    storage = QuarantineStorage(
        tmp_path / "quarantine"
    )

    rejected = [
        {
            "offer_id": "OFF004",
            "errors": "Invalid data allowance"
        }
    ]

    first = storage.save(rejected)
    second = storage.save(rejected)

    assert first != second
    assert first.exists()
    assert second.exists()
