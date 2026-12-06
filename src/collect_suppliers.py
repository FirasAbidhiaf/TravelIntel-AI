from pathlib import Path

from .suppliers.csv_supplier import CSVSupplier
from .suppliers.json_supplier import JSONSupplier
from .suppliers.manager import SupplierManager
from .storage.raw_storage import RawStorage
from .storage.quarantine_storage import QuarantineStorage
from .storage.database_loader import DatabaseLoader
from .pipeline import process_offers


PROJECT_DIR = Path(__file__).resolve().parent.parent


def run_multi_supplier_pipeline() -> dict:

    raw_storage = RawStorage(
        PROJECT_DIR / "data" / "raw"
    )

    quarantine_storage = QuarantineStorage(
        PROJECT_DIR / "data" / "quarantine"
    )

    suppliers = [
        CSVSupplier(
            PROJECT_DIR / "data" / "supplier_offers.csv",
            raw_storage,
            "supplier_a"
        ),
        JSONSupplier(
            PROJECT_DIR / "data" / "supplier_b_offers.json",
            raw_storage,
            "supplier_b"
        )
    ]

    manager = SupplierManager(suppliers)

    offers = manager.collect_all_offers()

    failures = manager.get_failures()

    print(f"Failed suppliers: {len(failures)}")

    for failure in failures:
        print(failure)

    if len(failures) == len(suppliers):
        raise RuntimeError("All supplier collections failed")

    valid, rejected = process_offers(offers)

    quarantine_path = quarantine_storage.save(rejected)
    database_loader = DatabaseLoader()

    loaded_count = database_loader.load(valid)

    print(f"Database offers processed: {loaded_count}")

    print(f"Total collected: {len(offers)}")
    print(f"Valid offers: {len(valid)}")
    print(f"Rejected offers: {len(rejected)}")

    if quarantine_path is not None:
        print(f"Quarantine saved to: {quarantine_path}")

    print("\n--- VALID OFFERS ---")

    for offer in valid:
        print(offer)

    print("\n--- REJECTED OFFERS ---")

    for offer in rejected:
        print(offer)

    return {
        "status": "partial_success" if failures else "success",
        "total_suppliers": len(suppliers),
        "failed_suppliers": len(failures),
        "total_collected": len(offers),
        "valid_offers": len(valid),
        "rejected_offers": len(rejected),
        "database_offers_processed": loaded_count,
        "supplier_failures": failures,
        "quarantine_path": str(quarantine_path) if quarantine_path else None
    }
if __name__ == "__main__":
    result = run_multi_supplier_pipeline()

    print("\n--- EXECUTION SUMMARY ---")
    print(result)
