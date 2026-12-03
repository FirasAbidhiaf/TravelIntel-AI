from src.pipeline import process_offers


def make_offer(supplier_id, offer_id="001"):

    return {
        "supplier_id": supplier_id,
        "offer_id": offer_id,
        "provider": "Orange",
        "country": "France",
        "data_gb": 10,
        "validity_days": 30,
        "price_eur": 12.99
    }


def test_same_id_different_suppliers():

    offers = [
        make_offer("supplier_a"),
        make_offer("supplier_b")
    ]

    valid, rejected = process_offers(offers)

    assert len(valid) == 2
    assert len(rejected) == 0


def test_same_id_same_supplier():

    offers = [
        make_offer("supplier_a"),
        make_offer("supplier_a")
    ]

    valid, rejected = process_offers(offers)

    assert len(valid) == 1
    assert len(rejected) == 1
    assert "Duplicate offer_id" in rejected[0]["errors"]


def test_duplicate_commercial_offer_same_supplier():

    offers = [
        make_offer("supplier_a", "001"),
        make_offer("supplier_a", "002")
    ]

    valid, rejected = process_offers(offers)

    assert len(valid) == 1
    assert len(rejected) == 1

    assert (
        "Duplicate commercial offer"
        in rejected[0]["errors"]
    )


def test_invalid_offer_does_not_reserve_id():

    invalid_offer = make_offer("supplier_a")
    invalid_offer["price_eur"] = -5

    valid_offer = make_offer("supplier_a")

    valid, rejected = process_offers([
        invalid_offer,
        valid_offer
    ])

    assert len(valid) == 1
    assert len(rejected) == 1


def test_supplier_identity_preserved():

    offers = [
        make_offer("supplier_a"),
        make_offer("supplier_b")
    ]

    valid, rejected = process_offers(offers)

    assert valid[0]["supplier_id"] == "supplier_a"
    assert valid[1]["supplier_id"] == "supplier_b"
