import csv
from pathlib import Path
from .base import SupplierAdapter


class CSVSupplier(SupplierAdapter):

    def __init__(self, file_path: str | Path):
        self.file_path = Path(file_path)

    def fetch_offers(self) -> list[dict]:

        if not self.file_path.exists():
            raise FileNotFoundError(
                f"Supplier file not found: {self.file_path}"
            )

        with self.file_path.open(
            "r", encoding="utf-8-sig", newline=""
        ) as file:
            reader = csv.DictReader(file)
            return list(reader)
