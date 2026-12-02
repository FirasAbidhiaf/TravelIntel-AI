import csv
import logging

from pathlib import Path

from .base import SupplierAdapter
from .schema_config import SUPPLIER_ALIASES
from ..storage.raw_storage import RawStorage
from ..quality.schema_detector import SchemaDetector
from ..quality.schema_evolution import SchemaEvolutionHandler


logger = logging.getLogger(__name__)


class CSVSupplier(SupplierAdapter):

    EXPECTED_FIELDS = {
        "offer_id",
        "provider",
        "country",
        "data_gb",
        "validity_days",
        "price_eur"
    }

    def __init__(
        self,
        file_path: str | Path,
        raw_storage: RawStorage | None = None,
        supplier_name: str = "supplier_a"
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

        with source.open(
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.DictReader(file)

            if not reader.fieldnames:
                raise ValueError("CSV file has no header")

            header = dict.fromkeys(reader.fieldnames)

            drift = self.schema_detector.detect(header)

            if not drift["has_drift"]:
                return list(reader)

            logger.warning(
                f"Schema drift detected in "
                f"{self.supplier_name}: {drift}"
            )

            adapted_header = self.schema_evolution.adapt(
                header
            )

            remaining_drift = self.schema_detector.detect(
                adapted_header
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

            return [
                self.schema_evolution.adapt(row)
                for row in reader
            ]
