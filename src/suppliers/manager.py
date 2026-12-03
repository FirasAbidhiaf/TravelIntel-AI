import logging

from .base import SupplierAdapter


logger = logging.getLogger(__name__)


class SupplierManager:

    def __init__(self, suppliers: list[SupplierAdapter]):

        self.suppliers = suppliers
        self.failures = []

    def collect_all_offers(self) -> list[dict]:

        all_offers = []
        self.failures = []

        for supplier in self.suppliers:

            supplier_name = getattr(
                supplier,
                "supplier_name",
                supplier.__class__.__name__
            )

            try:

                offers = supplier.fetch_offers()

                identified_offers = [
                    {
                        **offer,
                        "supplier_id": supplier_name
                    }
                    for offer in offers
                ]

                all_offers.extend(identified_offers)

                logger.info(
                    f"{supplier_name}: "
                    f"{len(offers)} offers collected"
                )

            except Exception as error:

                self.failures.append({
                    "supplier": supplier_name,
                    "error_type": type(error).__name__,
                    "error": str(error)
                })

                logger.exception(
                    f"Failed to collect from {supplier_name}"
                )

        return all_offers

    def get_failures(self) -> list[dict]:

        return self.failures.copy()
