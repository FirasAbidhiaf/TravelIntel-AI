import csv
from pathlib import Path

from .base import SupplierAdapter
from ..storage.raw_storage import RawStorage


class CSVSupplier(SupplierAdapter):

    def __init__(
        self,
        file_path: str | Path,
        raw_storage: RawStorage | None = None,
        supplier_name: str = "supplier_a"
    ):
        self.file_path = Path(file_path)
        self.raw_storage = raw_storage
        self.supplier_name = supplier_name

    def fetch_offers(self) -> list[dict]:

        if not self.file_path.exists():
            raise FileNotFoundError(
                f"Supplier file not found: {self.file_path}"
            )

        source = self.file_path

        if self.raw_storage is not None:
            source = self.raw_storage.save(
                self.supplier_name,
                self.file_path
            )

        with source.open(
            "r", encoding="utf-8-sig", newline=""
        ) as file:
            reader = csv.DictReader(file)
            return list(reader)
