from abc import ABC, abstractmethod


class SupplierAdapter(ABC):

    @abstractmethod
    def fetch_offers(self) -> list[dict]:
        pass