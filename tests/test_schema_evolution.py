from src.quality.schema_evolution import SchemaEvolutionHandler


def test_known_alias():

    handler = SchemaEvolutionHandler({
        "cost": ["total_price"]
    })

    result = handler.adapt({
        "id": "B001",
        "total_price": 12.99
    })

    assert result["cost"] == 12.99
    assert "total_price" not in result


def test_unknown_alias():

    handler = SchemaEvolutionHandler({
        "cost": ["total_price"]
    })

    result = handler.adapt({
        "amount": 1299
    })

    assert "cost" not in result
    assert result["amount"] == 1299


def test_existing_field_preserved():

    handler = SchemaEvolutionHandler({
        "cost": ["total_price"]
    })

    result = handler.adapt({
        "cost": 12.99,
        "total_price": 99.99
    })

    assert result["cost"] == 12.99


def test_original_record_unchanged():

    handler = SchemaEvolutionHandler({
        "cost": ["total_price"]
    })

    original = {
        "total_price": 12.99
    }

    result = handler.adapt(original)

    assert original == {"total_price": 12.99}
    assert result == {"cost": 12.99}


def test_ambiguous_aliases():

    handler = SchemaEvolutionHandler({
        "cost": ["total_price", "amount"]
    })

    result = handler.adapt({
        "total_price": 12.99,
        "amount": 1299
    })

    assert "cost" not in result
