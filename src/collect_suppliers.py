from pathlib import Path

from .suppliers.csv_supplier import CSVSupplier
from .suppliers.json_supplier import JSONSupplier
from .suppliers.manager import SupplierManager
from .pipeline import process_offers

PROJECT_DIR = Path(__file__).resolve().parent.parent


def main():

    suppliers = [
        CSVSupplier(
            PROJECT_DIR / "data" / "supplier_offers.csv"
        ),
        JSONSupplier(
            PROJECT_DIR / "data" / "supplier_b_offers.json"
        )
    ]

    manager = SupplierManager(suppliers)

    offers = manager.collect_all_offers()

    valid, rejected = process_offers(offers)

    print(f"Total collected: {len(offers)}")
    print(f"Valid offers: {len(valid)}")
    print(f"Rejected offers: {len(rejected)}")

    print("\n--- VALID OFFERS ---")

    for offer in valid:
        print(offer)

    print("\n--- REJECTED OFFERS ---")

    for offer in rejected:
        print(offer)


if __name__ == "__main__":
    main()
