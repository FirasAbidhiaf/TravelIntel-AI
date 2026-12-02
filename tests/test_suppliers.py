import json

from src.suppliers.csv_supplier import CSVSupplier
from src.suppliers.json_supplier import JSONSupplier
from src.suppliers.manager import SupplierManager


def test_csv_schema_evolution(tmp_path):

    source = tmp_path / "offers.csv"

    source.write_text(
        "offer_id,provider,country,data_gb,"
        "validity_days,total_price\n"
        "A001,Orange,France,10,30,12.99\n",
        encoding="utf-8"
    )

    supplier = CSVSupplier(source)

    offers = supplier.fetch_offers()

    assert len(offers) == 1
    assert offers[0]["price_eur"] == "12.99"
    assert "total_price" not in offers[0]


def test_json_schema_evolution(tmp_path):

    source = tmp_path / "offers.json"

    source.write_text(
        json.dumps([
            {
                "id": "B001",
                "operator": "Free",
                "destination": "France",
                "internet_mb": 10000,
                "duration": 30,
                "total_price": 12.99
            }
        ]),
        encoding="utf-8"
    )

    supplier = JSONSupplier(source)

    offers = supplier.fetch_offers()

    assert len(offers) == 1
    assert offers[0]["price_eur"] == 12.99
    assert offers[0]["data_gb"] == 10.0


def test_supplier_fault_tolerance(tmp_path):

    source = tmp_path / "offers.csv"

    source.write_text(
        "offer_id,provider,country,data_gb,"
        "validity_days,price_eur\n"
        "A001,Orange,France,10,30,12.99\n",
        encoding="utf-8"
    )

    working_supplier = CSVSupplier(source)

    failing_supplier = JSONSupplier(
        tmp_path / "missing.json"
    )

    manager = SupplierManager([
        working_supplier,
        failing_supplier
    ])

    offers = manager.collect_all_offers()

    failures = manager.get_failures()

    assert len(offers) == 1
    assert len(failures) == 1

    assert failures[0]["supplier"] == "supplier_b"

    assert failures[0]["error_type"] == "FileNotFoundError"
