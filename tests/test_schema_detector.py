from src.quality.schema_detector import SchemaDetector


def test_normal_schema():

    detector = SchemaDetector({"id", "cost"})

    result = detector.detect({
        "id": "B001",
        "cost": 12.99
    })

    assert result["has_drift"] is False
    assert result["missing_fields"] == []
    assert result["unexpected_fields"] == []


def test_missing_field():

    detector = SchemaDetector({"id", "cost"})

    result = detector.detect({
        "id": "B001"
    })

    assert result["has_drift"] is True
    assert result["missing_fields"] == ["cost"]


def test_unexpected_field():

    detector = SchemaDetector({"id", "cost"})

    result = detector.detect({
        "id": "B001",
        "cost": 12.99,
        "currency": "EUR"
    })

    assert result["has_drift"] is True
    assert result["unexpected_fields"] == ["currency"]


def test_renamed_field():

    detector = SchemaDetector({"id", "cost"})

    result = detector.detect({
        "id": "B001",
        "total_price": 12.99
    })

    assert result["has_drift"] is True
    assert result["missing_fields"] == ["cost"]
    assert result["unexpected_fields"] == ["total_price"]
