import csv

from src.pipeline import VALID_FILE
from src.storage.database_loader import DatabaseLoader


def import_offers():
    """Import validated CSV offers into PostgreSQL."""

    if not VALID_FILE.exists():
        raise FileNotFoundError(
            "Cleaned offers CSV not found. Run the pipeline first."
        )

    with VALID_FILE.open(
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as file:

       offers = [
    {
        **offer,
        "supplier_id": "supplier_a"
    }
    for offer in csv.DictReader(file)
]

    loader = DatabaseLoader()

    imported_count = loader.load(offers)

    print(
        f"Successfully processed {imported_count} offers!"
    )

    return imported_count


if __name__ == "__main__":
    import_offers()
