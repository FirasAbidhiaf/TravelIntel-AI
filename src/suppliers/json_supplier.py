import json
from pathlib import Path

from .base import SupplierAdapter
from ..storage.raw_storage import RawStorage


class JSONSupplier(SupplierAdapter):

    def __init__(
        self,
        file_path: str | Path,
        raw_storage: RawStorage | None = None,
        supplier_name: str = "supplier_b"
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

        with source.open("r", encoding="utf-8") as file:
            raw_offers = json.load(file)

        normalized_offers = []

        for offer in raw_offers:
            normalized_offers.append(
                self.normalize_offer(offer)
            )

        return normalized_offers

    def normalize_offer(self, offer: dict) -> dict:

        return {
            "offer_id": offer.get("id"),
            "provider": offer.get("operator"),
            "country": offer.get("destination"),
            "data_gb": self.convert_to_gb(
                offer.get("internet_mb")
            ),
            "validity_days": offer.get("duration"),
            "price_eur": offer.get("cost")
        }

    @staticmethod
    def convert_to_gb(value):
        try:
            return float(value) / 1000
        except (ValueError, TypeError):
            return None
