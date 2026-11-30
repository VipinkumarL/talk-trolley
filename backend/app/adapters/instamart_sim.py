from .base import RetailerAdapter


class InstamartSimulator(RetailerAdapter):
    name = "Swiggy Instamart"

    def quote(self, requested_items, catalogue):
        from ..services.comparator import build_platform_quote
        return build_platform_quote("instamart", requested_items, catalogue)
