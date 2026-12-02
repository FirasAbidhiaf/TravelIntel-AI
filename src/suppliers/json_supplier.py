import json
import logging

from pathlib import Path

from .base import SupplierAdapter
from .schema_config import SUPPLIER_ALIASES
from ..storage.raw_storage import RawStorage
from ..quality.schema_detector import SchemaDetector
from ..quality.schema_evolution import SchemaEvolutionHandler


logger = logging.getLogger(__name__)


class JSONSupplier(SupplierAdapter):

    EXPECTED_FIELDS = {
        "id",
        "operator",
        "destination",
        "internet_mb",
        "duration",
        "cost"
    }

    def __init__(
        self,
        file_path: str | Path,
        raw_storage: RawStorage | None = None,
        supplier_name: str = "supplier_b"
    ):

        self.file_path = Path(file_path)
        self.raw_storage = raw_storage
        self.supplier_name = supplier_name

        self.schema_detector = SchemaDetector(
            self.EXPECTED_FIELDS
        )

        self.schema_evolution = SchemaEvolutionHandler(
            SUPPLIER_ALIASES.get(self.supplier_name, {})
        )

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

        if not isinstance(raw_offers, list):
            raise ValueError("Expected a JSON list of offers")

        normalized_offers = []

        for offer in raw_offers:

            if not isinstance(offer, dict):
                raise ValueError(
                    "Expected each offer to be a dictionary"
                )

            drift = self.schema_detector.detect(offer)

            if drift["has_drift"]:

                logger.warning(
                    f"Schema drift detected in "
                    f"{self.supplier_name}: {drift}"
                )

                offer = self.schema_evolution.adapt(offer)

                remaining_drift = self.schema_detector.detect(
                    offer
                )

                if not remaining_drift["has_drift"]:
                    logger.info(
                        f"Schema successfully adapted for "
                        f"{self.supplier_name}"
                    )

                else:
                    logger.warning(
                        f"Remaining schema drift in "
                        f"{self.supplier_name}: {remaining_drift}"
                    )

            try:
                data_gb = float(
                    offer.get("internet_mb")
                ) / 1000

            except (TypeError, ValueError):
                data_gb = None

            normalized_offers.append({
                "offer_id": offer.get("id"),
                "provider": offer.get("operator"),
                "country": offer.get("destination"),
                "data_gb": data_gb,
                "validity_days": offer.get("duration"),
                "price_eur": offer.get("cost")
            })

        return normalized_offers
