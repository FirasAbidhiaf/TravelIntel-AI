from .base import SupplierAdapter


class SupplierManager:

    def __init__(self, suppliers: list[SupplierAdapter]):
        self.suppliers = suppliers

    def collect_all_offers(self) -> list[dict]:

        all_offers = []

        for supplier in self.suppliers:

            offers = supplier.fetch_offers()

            all_offers.extend(offers)

        return all_offers
