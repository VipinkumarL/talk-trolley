from abc import ABC, abstractmethod


class RetailerAdapter(ABC):
    name: str
    source: str = "simulated"

    @abstractmethod
    def quote(self, requested_items: list[dict], catalogue: list[dict]) -> dict:
        raise NotImplementedError
